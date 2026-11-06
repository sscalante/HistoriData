import csv
import io
import json
import logging
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.db.session import get_session
from app.models import Documento, Proyecto
from app.models.entidad_extraida import EntidadExtraida
from app.models.relacion import Relacion

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/export", tags=["exportacion"])


def _documento_a_dict(doc: Documento) -> dict:
    """Serializa el documento separando ficha técnica e histórica."""
    ficha_tecnica = {
        "hash_sha256": doc.hash_sha256,
        "tamano_bytes": doc.tamano_bytes,
        "formato": doc.formato,
        "paginas": doc.paginas,
        "requiere_ocr": doc.requiere_ocr,
        "ocr_aplicado": doc.ocr_aplicado,
        "metodo_extraccion": doc.metodo_extraccion,
        "confianza_extraccion": doc.confianza_extraccion,
        "tiempo_procesamiento_ms": doc.tiempo_procesamiento_ms,
        "num_entidades": doc.num_entidades,
        "procesado": doc.procesado,
        "fecha_procesamiento": doc.fecha_procesamiento.isoformat() if doc.fecha_procesamiento else None,
        "creado": doc.creado.isoformat() if doc.creado else None,
    }
    ficha_historica = {
        "signatura": doc.signatura,
        "fondo": doc.fondo,
        "coleccion": doc.coleccion,
        "serie": doc.serie,
        "legajo": doc.legajo,
        "expediente": doc.expediente,
        "folio_inicio": doc.folio_inicio,
        "folio_fin": doc.folio_fin,
        "repositorio": doc.repositorio,
        "fecha_documento": doc.fecha_documento,
        "lugar_expedicion": doc.lugar_expedicion,
        "tipo_documental": doc.tipo_documental,
        "idioma": doc.idioma,
        "soporte": doc.soporte,
    }
    return {
        "id": doc.id,
        "nombre": doc.nombre,
        "ruta_archivo": doc.ruta_archivo,
        "proyecto_id": doc.proyecto_id,
        "fuente_id": doc.fuente_id,
        "contenido_texto": doc.contenido_texto,
        "contenido_markdown": doc.contenido_markdown,
        "ficha_tecnica": ficha_tecnica,
        "ficha_historica": ficha_historica,
    }


def _entidad_a_dict(ent: EntidadExtraida, doc_nombre: str = None) -> dict:
    return {
        "id": ent.id,
        "documento_id": ent.documento_id,
        "documento_nombre": doc_nombre,
        "tipo": ent.tipo,
        "texto": ent.texto,
        "normalizado": ent.normalizado,
        "confianza": ent.confianza,
        "frecuencia": ent.frecuencia,
        "segmento": ent.segmento,
        "contexto": ent.contexto,
        "estrategias": json.loads(ent.estrategias) if ent.estrategias else [],
        "entidad_curada_tipo": ent.entidad_curada_tipo,
        "entidad_curada_id": ent.entidad_curada_id,
    }


@router.get("/documento/{documento_id}")
def exportar_documento(documento_id: int, formato: str = Query("json", pattern="^(json|csv)$"),
                       db: Session = Depends(get_session)):
    """Exporta un documento con fichas técnica e histórica + entidades.

    - ``formato=json``: objeto completo (documento + entidades).
    - ``formato=csv``: CSV de las entidades del documento.
    """
    doc = db.query(Documento).filter(Documento.id == documento_id).first()
    if not doc:
        raise HTTPException(404, "Documento no encontrado")

    entidades = (
        db.query(EntidadExtraida)
        .filter(EntidadExtraida.documento_id == documento_id)
        .order_by(EntidadExtraida.tipo, EntidadExtraida.texto)
        .all()
    )

    if formato == "csv":
        buf = io.StringIO()
        campos = ["id", "tipo", "texto", "normalizado", "confianza", "frecuencia",
                  "segmento", "documento_nombre", "entidad_curada_tipo", "entidad_curada_id"]
        w = csv.DictWriter(buf, fieldnames=campos, extrasaction="ignore")
        w.writeheader()
        for e in entidades:
            w.writerow(_entidad_a_dict(e, doc.nombre))
        buf.seek(0)
        nombre = f"documento_{documento_id}_entidades.csv"
        return StreamingResponse(
            iter([buf.getvalue()]),
            media_type="text/csv; charset=utf-8",
            headers={"Content-Disposition": f"attachment; filename={nombre}"},
        )

    relaciones = db.query(Relacion).filter(Relacion.id_a == 0).all()
    return {
        "documento": _documento_a_dict(doc),
        "entidades": [_entidad_a_dict(e, doc.nombre) for e in entidades],
        "relaciones": [
            {"tipo_a": r.tipo_a, "tipo_b": r.tipo_b, "tipo_relacion": r.tipo_relacion, "peso": r.peso}
            for r in relaciones
        ],
        "resumen": {
            "total_entidades": len(entidades),
            "por_tipo": _conteos(entidades),
        },
    }


@router.get("/proyecto/{proyecto_id}")
def exportar_proyecto(proyecto_id: int, db: Session = Depends(get_session)):
    """Exporta todo un proyecto: ficha + documentos + entidades (JSON)."""
    proyecto = db.query(Proyecto).filter(Proyecto.id == proyecto_id).first()
    if not proyecto:
        raise HTTPException(404, "Proyecto no encontrado")

    docs = db.query(Documento).filter(Documento.proyecto_id == proyecto_id).all()
    salida = {
        "proyecto": {
            "id": proyecto.id,
            "nombre": proyecto.nombre,
            "descripcion": proyecto.descripcion,
            "tema": proyecto.tema,
            "periodo": proyecto.periodo,
            "region": proyecto.region,
            "idiomas_fuente": proyecto.idiomas_fuente,
            "notas": proyecto.notas,
        },
        "documentos": [],
    }
    for doc in docs:
        entidades = db.query(EntidadExtraida).filter(
            EntidadExtraida.documento_id == doc.id
        ).all()
        salida["documentos"].append({
            **_documento_a_dict(doc),
            "entidades": [_entidad_a_dict(e, doc.nombre) for e in entidades],
        })
    return salida


def _conteos(entidades) -> dict:
    conteos = {}
    for e in entidades:
        conteos[e.tipo] = conteos.get(e.tipo, 0) + 1
    return conteos


@router.get("/neo4j/documento/{documento_id}")
def exportar_neo4j_documento(documento_id: int, db: Session = Depends(get_session)):
    """Exporta un documento como archivo Cypher para Neo4j."""
    doc = db.query(Documento).filter(Documento.id == documento_id).first()
    if not doc:
        raise HTTPException(404, "Documento no encontrado")
    entidades = db.query(EntidadExtraida).filter(
        EntidadExtraida.documento_id == documento_id
    ).all()

    safe = lambda s: str(s).replace("\\", "\\\\").replace("'", "\\'")
    lines = [
        "// HistoriData — exportación Neo4j",
        f"// Documento: {safe(doc.nombre)}",
        "// Usar: copy this into Neo4j Browser or `neo4j-admin database import --nodes=...`",
        "",
    ]

    # nodos únicos por tipo+texto+documento
    vistos_ent = set()
    for e in entidades:
        key = f"{e.tipo}::{e.texto}::{e.documento_id}"
        if key in vistos_ent:
            continue
        vistos_ent.add(key)
        props = {
            "texto": e.texto,
            "tipo": e.tipo,
            "confianza": float(e.confianza or 0),
            "frecuencia": int(e.frecuencia),
        }
        if e.segmento:
            props["segmento"] = e.segmento
        props_str = ", ".join(f"{k}: '{safe(v)}'" if isinstance(v, str) else f"{k}: {v}" for k, v in props.items())
        nodo_id = str(uuid.uuid5(uuid.NAMESPACE_URL, key)).replace("-", "")[:15]
        lines.append(f"CREATE (n{nodo_id}:{e.tipo} {{{props_str}}});")

    # relación EXTRACTED_IN: cada entidad → documento
    for e in entidades:
        nodo_id = str(uuid.uuid5(uuid.NAMESPACE_URL, f"{e.tipo}::{e.texto}::{e.documento_id}")).replace("-", "")[:15]
        lines.append(f"MATCH (n{nodo_id}) MERGE (d{doc.id} {{id: {doc.id}}}) CREATE (n{nodo_id})-[:EXTRACTED_IN {{segmento: '{safe(e.segmento or '')}'}}]->(d{doc.id})")

    lines.append(f"MERGE (d{doc.id}:Documento {{id: {doc.id}, nombre: '{safe(doc.nombre)}'}})")

    # relaciones internas del documento
    for r in db.query(Relacion).filter(Relacion.id_a == 0).all():
        lines.append(f"// relación: {r.tipo_a} {r.tipo_relacion} {r.tipo_b}")

    cypher = "\n".join(lines) + "\n"
    return StreamingResponse(
        iter([cypher]),
        media_type="text/plain",
        headers={"Content-Disposition": f"attachment; filename=documento_{documento_id}.cypher"},
    )
