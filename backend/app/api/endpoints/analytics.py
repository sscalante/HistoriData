from fastapi import APIRouter, Depends, Query, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy import func, text, and_, desc
from typing import Optional
import csv
import io

from app.db.session import get_session
import app.models as models

router = APIRouter(prefix="/api/analytics")


@router.get("/summary")
def summary(session: Session = Depends(get_session)):
    return {
        "fuentes": session.query(models.Fuente).count(),
        "personas": session.query(models.Persona).count(),
        "lugares": session.query(models.Lugar).count(),
        "instituciones": session.query(models.Institucion).count(),
        "eventos": session.query(models.Evento).count(),
        "conceptos": session.query(models.Concepto).count(),
        "autores": session.query(models.Autor).count(),
        "citas": session.query(models.Cita).count(),
        "etiquetas": session.query(models.Etiqueta).count(),
        "notas": session.query(models.Nota).count(),
    }


@router.get("/cooccurrence")
def cooccurrence(tipo: str = Query("personas"), limit: int = Query(30, ge=1, le=200), session: Session = Depends(get_session)):
    """Co-ocurrencia de entidades extraídas en los mismos documentos."""
    from app.models.entidad_extraida import EntidadExtraida
    
    # Mapear plural a singular (el frontend envía plural)
    tipo_map = {
        "personas": "persona",
        "lugares": "lugar",
        "instituciones": "institucion",
        "eventos": "evento",
        "conceptos": "concepto",
        "cargos": "cargo",
        "fechas": "fecha",
    }
    tipo_db = tipo_map.get(tipo, tipo)
    
    # Filtrar entidades por tipo
    entidades = session.query(EntidadExtraida).filter(
        EntidadExtraida.tipo == tipo_db,
        EntidadExtraida.documento_id.isnot(None)
    ).all()
    
    if not entidades:
        return {"nodos": [], "enlaces": []}
    
    # Agrupar por documento_id para encontrar co-ocurrencias
    from collections import defaultdict
    doc_entidades = defaultdict(list)
    for e in entidades:
        doc_entidades[e.documento_id].append(e.texto)
    
    # Contar co-ocurrencias
    cooc = defaultdict(int)
    for doc_id, textos in doc_entidades.items():
        for i, t1 in enumerate(textos):
            for t2 in textos[i+1:]:
                key = tuple(sorted([t1, t2]))
                cooc[key] += 1
    
    # Ordenar y limitar
    top_cooc = sorted(cooc.items(), key=lambda x: x[1], reverse=True)[:limit]
    
    # Construir nodos y enlaces
    all_entities = set()
    for (t1, t2), _ in top_cooc:
        all_entities.add(t1)
        all_entities.add(t2)
    
    entity_list = list(all_entities)
    entity_to_id = {name: i for i, name in enumerate(entity_list)}
    
    nodos = [{"id": entity_to_id[name], "name": name, "group": 1} for name in entity_list]
    enlaces = [{"source": entity_to_id[t1], "target": entity_to_id[t2], "weight": w} for (t1, t2), w in top_cooc]
    
    return {"nodos": nodos, "enlaces": enlaces}


@router.get("/top-entities")
def top_entities_extraidas(limit: int = Query(10, ge=1, le=50), session: Session = Depends(get_session)):
    from app.models.entidad_extraida import EntidadExtraida
    rows = session.query(EntidadExtraida.texto, func.count(EntidadExtraida.id).label("total")) \
        .group_by(EntidadExtraida.texto) \
        .order_by(desc("total")) \
        .limit(limit) \
        .all()
    return [{"name": r.texto, "value": r.total} for r in rows]


@router.get("/resumen")
def resumen(session: Session = Depends(get_session)):
    from app.models.entidad_extraida import EntidadExtraida
    from app.models.documento import Documento
    tipos = session.query(EntidadExtraida.tipo, func.count(EntidadExtraida.id).label("count")) \
        .group_by(EntidadExtraida.tipo).all()
    docs = session.query(Documento).count()
    total = sum(t.count for t in tipos)
    data = {t.tipo: t.count for t in tipos}
    data["total"] = total
    data["documentos"] = docs
    return data


@router.get("/entities-table")
def entities_table(tipo: Optional[str] = Query(None), search: str = Query(""), limit: int = Query(100, ge=1, le=500), offset: int = Query(0, ge=0), session: Session = Depends(get_session)):
    configs = [
        ("personas", models.Persona, models.fuente_persona, "persona_id", "nombre", ("fecha_nacimiento", "fecha_muerte"), "nacionalidad"),
        ("lugares", models.Lugar, models.fuente_lugar, "lugar_id", "nombre", (), "pais"),
        ("instituciones", models.Institucion, models.fuente_institucion, "institucion_id", "nombre", ("fecha_fundacion",), "pais"),
        ("eventos", models.Evento, models.evento_fuente, "evento_id", "titulo", ("fecha_inicio", "fecha_fin"), None),
        ("conceptos", models.Concepto, models.fuente_concepto, "concepto_id", "termino", (), "ambito"),
        ("autores", models.Autor, models.fuente_autor, "autor_id", "nombre", ("fecha_nacimiento", "fecha_muerte"), "nacionalidad"),
    ]
    if tipo:
        configs = [c for c in configs if c[0] == tipo]
    resultados = []
    for tipo_key, modelo, tabla_rel, fk_col, col_nombre, cols_anios, col_lugar in configs:
        q = session.query(modelo, func.count(tabla_rel.c[fk_col]).label("total"))
        q = q.outerjoin(tabla_rel, getattr(modelo, "id") == tabla_rel.c[fk_col])
        q = q.group_by(modelo.id)
        if search:
            q = q.filter(getattr(modelo, col_nombre).ilike(f"%{search}%"))
        q = q.order_by(text("total DESC")).limit(limit).offset(offset)
        for ent, total in q.all():
            nombre = str(getattr(ent, col_nombre, ""))
            apellido = getattr(ent, "apellido", None)
            nombre_completo = f"{nombre} {apellido}".strip() if apellido else nombre
            anios_parts = []
            for col in cols_anios:
                val = getattr(ent, col, None)
                if val:
                    anios_parts.append(str(val))
            anios = " – ".join(anios_parts) if anios_parts else ""
            lugar = ""
            if col_lugar:
                val = getattr(ent, col_lugar, None)
                if val:
                    lugar = str(val)
            resultados.append({"id": ent.id, "nombre": nombre_completo, "tipo": tipo_key, "anios": anios, "lugar": lugar, "menciones": total})
    return resultados


@router.get("/timeline")
def timeline(session: Session = Depends(get_session)):
    from app.models.entidad_extraida import EntidadExtraida
    import re
    import json

    fechas_extraidas = session.query(EntidadExtraida.texto, EntidadExtraida.metadata_json) \
        .filter(EntidadExtraida.tipo == "fecha").all()

    timeline_data = []
    for texto, meta in fechas_extraidas:
        anio_match = re.search(r"\b(\d{4})\b", texto)
        if anio_match:
            anio = int(anio_match.group(1))
            if 1000 <= anio <= 2100:
                timeline_data.append({"texto": texto, "anio": anio})

    timeline_data.sort(key=lambda x: x["anio"])

    anios_conteo = {}
    for item in timeline_data:
        anio = item["anio"]
        if anio not in anios_conteo:
            anios_conteo[anio] = 0
        anios_conteo[anio] += 1

    return {
        "fechas": timeline_data,
        "por_anio": [{"anio": a, "cantidad": c} for a, c in sorted(anios_conteo.items())],
        "total_fechas": len(timeline_data),
    }


@router.get("/export-entities")
def export_entities_csv(
    tipo: Optional[str] = Query(None),
    session: Session = Depends(get_session)
):
    from app.models.entidad_extraida import EntidadExtraida

    query = session.query(EntidadExtraida)
    if tipo:
        query = query.filter(EntidadExtraida.tipo == tipo)
    entidades = query.order_by(EntidadExtraida.tipo, EntidadExtraida.texto).all()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["ID", "Tipo", "Texto", "Confianza", "Frecuencia", "Contexto", "Estrategias", "Documento"])

    for e in entidades:
        writer.writerow([
            e.id,
            e.tipo,
            e.texto,
            round(e.confianza, 4) if e.confianza else "",
            e.frecuencia or "",
            (e.contexto or "")[:200],
            e.estrategias or "",
            e.documento_nombre if hasattr(e, 'documento_nombre') else "",
        ])

    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=entidades_{tipo or 'todas'}.csv"}
    )
