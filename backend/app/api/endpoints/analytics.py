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
    cfg = {
        "personas": ("fuente_persona", "persona_id", models.Persona, "nombre"),
        "lugares": ("fuente_lugar", "lugar_id", models.Lugar, "nombre"),
        "instituciones": ("fuente_institucion", "institucion_id", models.Institucion, "nombre"),
        "eventos": ("evento_fuente", "evento_id", models.Evento, "titulo"),
    }
    if tipo not in cfg:
        return {"error": f"Tipo no valido. Opciones: {list(cfg.keys())}"}
    tname, fk, modelo, name_col = cfg[tipo]
    rows = session.execute(text(f"""
        SELECT a.{fk} AS id_a, b.{fk} AS id_b, COUNT(*) AS peso
        FROM {tname} a JOIN {tname} b ON a.fuente_id = b.fuente_id
        WHERE a.{fk} < b.{fk}
        GROUP BY a.{fk}, b.{fk}
        ORDER BY peso DESC LIMIT :lim
    """), {"lim": limit}).fetchall()
    ids = set()
    for r in rows:
        ids.add(r.id_a)
        ids.add(r.id_b)
    entities = {e.id: str(getattr(e, name_col, e.id)) for e in session.query(modelo).filter(modelo.id.in_(ids)).all()}
    nodos = [{"id": eid, "name": entities.get(eid, f"#{eid}"), "group": 1} for eid in ids]
    enlaces = [{"source": r.id_a, "target": r.id_b, "weight": r.peso} for r in rows]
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
    from app.models.entidad_extraida import EntidadExtraida, Documento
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
