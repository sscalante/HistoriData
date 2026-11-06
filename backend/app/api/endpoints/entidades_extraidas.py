from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from typing import Optional

from app.db.session import get_session
from app.models.entidad_extraida import EntidadExtraida
from app.models.documento import Documento
from app.api.schemas.entidad_extraida import EntidadExtraidaResponse
from app.api.deps import get_current_user_id
import app.models as models

router = APIRouter(prefix="/api/entidades-extraidas")


from pydantic import BaseModel


class EntidadExtraidaCreate(BaseModel):
    texto: str
    tipo: str
    documento_id: Optional[int] = None
    confianza: float = 1.0
    contexto: Optional[str] = None
    normalizado: Optional[str] = None
    segmento: Optional[str] = None


def _entidades_por_usuario(q, user_id: str):
    """Filtra entidades por user_id del documento asociado."""
    return q.filter(Documento.user_id == user_id)


@router.post("", status_code=201)
def crear_entidad_manual(
    data: EntidadExtraidaCreate,
    db: Session = Depends(get_session),
    user_id: str = Depends(get_current_user_id),
):
    """Ingreso manual de una entidad (ficha historiográfica)."""
    import json
    texto = data.texto.strip()
    if not texto:
        raise HTTPException(400, "El texto no puede estar vacío")
    if data.documento_id is not None:
        doc = db.query(Documento).filter(
            Documento.id == data.documento_id,
            Documento.user_id == user_id,
        ).first()
        if not doc:
            raise HTTPException(404, "Documento no encontrado")
    ent = EntidadExtraida(
        documento_id=data.documento_id,
        tipo=data.tipo.lower().strip(),
        texto=texto,
        confianza=data.confianza,
        contexto=data.contexto,
        normalizado=data.normalizado or texto,
        frecuencia=1,
        estrategias=json.dumps(["manual"]),
        segmento=data.segmento,
    )
    db.add(ent)
    db.commit()
    db.refresh(ent)
    return ent


@router.get("")
def listar_entidades(
    tipo: Optional[str] = Query(None),
    search: str = Query("", max_length=200),
    page: int = Query(1, ge=1),
    per_page: int = Query(50, ge=1, le=500),
    db: Session = Depends(get_session),
    user_id: str = Depends(get_current_user_id),
):
    q = db.query(EntidadExtraida, Documento.nombre.label("documento_nombre")).join(
        Documento, EntidadExtraida.documento_id == Documento.id, isouter=True
    )
    q = _entidades_por_usuario(q, user_id)
    if tipo:
        q = q.filter(EntidadExtraida.tipo == tipo.lower())
    if search:
        q = q.filter(EntidadExtraida.texto.ilike(f"%{search}%"))
    total = q.count()
    rows = q.order_by(desc(EntidadExtraida.confianza), EntidadExtraida.texto).offset(
        (page - 1) * per_page
    ).limit(per_page).all()
    import json
    items = []
    for ent, doc_nombre in rows:
        d = {c.name: getattr(ent, c.name) for c in ent.__table__.columns}
        d["documento_nombre"] = doc_nombre
        for campo in ("estrategias", "metadata_json"):
            if isinstance(d.get(campo), str):
                try:
                    d[campo] = json.loads(d[campo])
                except (json.JSONDecodeError, TypeError):
                    pass
        items.append(d)
    return {"items": items, "total": total, "page": page, "per_page": per_page}


@router.get("/stats")
def stats_tipos(
    db: Session = Depends(get_session),
    user_id: str = Depends(get_current_user_id),
):
    q = (
        db.query(EntidadExtraida.tipo, func.count(EntidadExtraida.id).label("count"))
        .join(Documento, EntidadExtraida.documento_id == Documento.id, isouter=True)
        .filter(Documento.user_id == user_id)
        .group_by(EntidadExtraida.tipo)
        .order_by(desc("count"))
    )
    rows = q.all()
    return [{"tipo": r.tipo, "count": r.count} for r in rows]


@router.get("/agrupadas")
def listar_agrupadas(
    tipo: Optional[str] = Query(None),
    search: str = Query("", max_length=200),
    page: int = Query(1, ge=1),
    per_page: int = Query(50, ge=1, le=500),
    db: Session = Depends(get_session),
    user_id: str = Depends(get_current_user_id),
):
    q = (
        db.query(
            EntidadExtraida.texto,
            EntidadExtraida.tipo,
            func.sum(EntidadExtraida.frecuencia).label("total_ocurrencias"),
            func.count(func.distinct(EntidadExtraida.documento_id)).label("total_documentos"),
            func.max(EntidadExtraida.confianza).label("confianza"),
            func.group_concat(func.distinct(Documento.nombre)).label("documentos_nombre"),
        )
        .join(Documento, EntidadExtraida.documento_id == Documento.id, isouter=True)
        .filter(Documento.user_id == user_id)
    )
    if tipo:
        q = q.filter(EntidadExtraida.tipo == tipo.lower())
    if search:
        q = q.filter(EntidadExtraida.texto.ilike(f"%{search}%"))
    q = q.group_by(EntidadExtraida.texto, EntidadExtraida.tipo)
    total = q.count()
    rows = q.order_by(desc("total_ocurrencias"), EntidadExtraida.texto).offset(
        (page - 1) * per_page
    ).limit(per_page).all()

    import json
    items = []
    for r in rows:
        docs_str = r.documentos_nombre or ""
        docs = [d for d in docs_str.split(",") if d.strip()] if docs_str else []
        items.append({
            "texto": r.texto,
            "tipo": r.tipo,
            "total_ocurrencias": r.total_ocurrencias or 0,
            "total_documentos": r.total_documentos or 0,
            "confianza": round(r.confianza or 0, 4),
            "documentos": docs,
        })

    q_all = db.query(
        func.sum(EntidadExtraida.frecuencia).label("suma"),
        func.count(func.distinct(EntidadExtraida.texto)).label("unicas"),
        func.count(func.distinct(EntidadExtraida.documento_id)).label("documentos"),
    ).join(Documento, EntidadExtraida.documento_id == Documento.id, isouter=True).filter(
        Documento.user_id == user_id
    )
    if tipo:
        q_all = q_all.filter(EntidadExtraida.tipo == tipo.lower())
    stats = q_all.first()

    return {
        "items": items,
        "total": total,
        "page": page,
        "per_page": per_page,
        "stats": {
            "total_ocurrencias": stats.suma or 0,
            "entidades_unicas": stats.unicas or 0,
            "documentos": stats.documentos or 0,
        },
    }


@router.delete("/{entidad_id}")
def eliminar_entidad(
    entidad_id: int,
    db: Session = Depends(get_session),
    user_id: str = Depends(get_current_user_id),
):
    ent = (
        db.query(EntidadExtraida)
        .join(Documento, EntidadExtraida.documento_id == Documento.id, isouter=True)
        .filter(EntidadExtraida.id == entidad_id, Documento.user_id == user_id)
        .first()
    )
    if not ent:
        raise HTTPException(404, "Entidad no encontrada")
    db.delete(ent)
    db.commit()
    return {"eliminado": True}


@router.post("/promover")
def promover_por_texto(
    texto: str = Query(...),
    tipo: str = Query(...),
    db: Session = Depends(get_session),
    user_id: str = Depends(get_current_user_id),
):
    resultado = _promover(texto.strip(), tipo.lower(), db)
    db.commit()
    return resultado


@router.post("/promover-lote")
def promover_lote(
    body: dict,
    db: Session = Depends(get_session),
    user_id: str = Depends(get_current_user_id),
):
    entidades = body.get("entidades", []) or []
    if not entidades:
        raise HTTPException(400, "Sin entidades para promover")

    vistos = set()
    resultados = []
    for ent in entidades:
        if not isinstance(ent, dict):
            continue
        texto = (ent.get("texto") or "").strip()
        tipo = (ent.get("tipo") or "").strip().lower()
        if not texto or not tipo:
            continue
        clave = (tipo, texto)
        if clave in vistos:
            continue
        vistos.add(clave)
        try:
            res = _promover(texto, tipo, db)
            resultados.append({"texto": texto, "tipo": tipo, **res})
        except HTTPException:
            resultados.append({"texto": texto, "tipo": tipo, "promovido": False, "motivo": "tipo_no_soportado"})

    db.commit()
    return {
        "procesadas": len(resultados),
        "promovidas": sum(1 for r in resultados if r.get("promovido")),
        "ya_existen": sum(1 for r in resultados if r.get("motivo") == "ya existe"),
        "no_soportadas": sum(1 for r in resultados if r.get("motivo") == "tipo_no_soportado"),
        "resultados": resultados,
    }


@router.post("/{entidad_id}/promover")
def promover_entidad(
    entidad_id: int,
    db: Session = Depends(get_session),
    user_id: str = Depends(get_current_user_id),
):
    ent = (
        db.query(EntidadExtraida)
        .join(Documento, EntidadExtraida.documento_id == Documento.id, isouter=True)
        .filter(EntidadExtraida.id == entidad_id, Documento.user_id == user_id)
        .first()
    )
    if not ent:
        raise HTTPException(404, "Entidad no encontrada")
    resultado = _promover(ent.texto.strip(), ent.tipo.lower(), db)
    db.commit()
    return resultado


def _vincular_curada(db: Session, texto: str, tipo: str, curada_id: int):
    """Marca las entidades extraídas (texto, tipo) con el id de su versión curada."""
    db.query(EntidadExtraida).filter(
        EntidadExtraida.texto == texto,
        EntidadExtraida.tipo == tipo,
    ).update(
        {"entidad_curada_tipo": tipo, "entidad_curada_id": curada_id},
        synchronize_session=False,
    )


def _promover(texto: str, tipo: str, db: Session):
    if not texto:
        raise HTTPException(400, "Texto vacío")

    if tipo == "persona":
        nombre_completo = texto
        partes = texto.split()
        nombre = partes[0] if partes else texto
        apellido = " ".join(partes[1:]) if len(partes) > 1 else None
        existente = db.query(models.Persona).filter(
            models.Persona.nombre.ilike(nombre)
        ).first()
        if not existente:
            obj = models.Persona(nombre=nombre_completo, apellido=apellido)
            db.add(obj)
            db.flush()
            _vincular_curada(db, texto, tipo, obj.id)
            return {"promovido": True, "tipo": tipo, "id": obj.id, "nombre": nombre_completo}
        _vincular_curada(db, texto, tipo, existente.id)
        return {"promovido": False, "tipo": tipo, "id": existente.id, "nombre": nombre_completo, "motivo": "ya existe"}

    elif tipo == "lugar":
        existente = db.query(models.Lugar).filter(
            models.Lugar.nombre.ilike(texto)
        ).first()
        if not existente:
            obj = models.Lugar(nombre=texto)
            db.add(obj)
            db.flush()
            _vincular_curada(db, texto, tipo, obj.id)
            return {"promovido": True, "tipo": tipo, "id": obj.id, "nombre": texto}
        _vincular_curada(db, texto, tipo, existente.id)
        return {"promovido": False, "tipo": tipo, "id": existente.id, "nombre": texto, "motivo": "ya existe"}

    elif tipo == "institucion":
        existente = db.query(models.Institucion).filter(
            models.Institucion.nombre.ilike(texto)
        ).first()
        if not existente:
            obj = models.Institucion(nombre=texto)
            db.add(obj)
            db.flush()
            _vincular_curada(db, texto, tipo, obj.id)
            return {"promovido": True, "tipo": tipo, "id": obj.id, "nombre": texto}
        _vincular_curada(db, texto, tipo, existente.id)
        return {"promovido": False, "tipo": tipo, "id": existente.id, "nombre": texto, "motivo": "ya existe"}

    elif tipo == "evento":
        existente = db.query(models.Evento).filter(
            models.Evento.titulo.ilike(texto)
        ).first()
        if not existente:
            obj = models.Evento(titulo=texto)
            db.add(obj)
            db.flush()
            _vincular_curada(db, texto, tipo, obj.id)
            return {"promovido": True, "tipo": tipo, "id": obj.id, "nombre": texto}
        _vincular_curada(db, texto, tipo, existente.id)
        return {"promovido": False, "tipo": tipo, "id": existente.id, "nombre": texto, "motivo": "ya existe"}

    elif tipo == "concepto":
        existente = db.query(models.Concepto).filter(
            models.Concepto.termino.ilike(texto)
        ).first()
        if not existente:
            obj = models.Concepto(termino=texto)
            db.add(obj)
            db.flush()
            _vincular_curada(db, texto, tipo, obj.id)
            return {"promovido": True, "tipo": tipo, "id": obj.id, "nombre": texto}
        _vincular_curada(db, texto, tipo, existente.id)
        return {"promovido": False, "tipo": tipo, "id": existente.id, "nombre": texto, "motivo": "ya existe"}

    elif tipo == "cargo":
        existente = db.query(models.Cargo).filter(
            models.Cargo.nombre.ilike(texto)
        ).first()
        if not existente:
            obj = models.Cargo(nombre=texto)
            db.add(obj)
            db.flush()
            _vincular_curada(db, texto, tipo, obj.id)
            return {"promovido": True, "tipo": tipo, "id": obj.id, "nombre": texto}
        _vincular_curada(db, texto, tipo, existente.id)
        return {"promovido": False, "tipo": tipo, "id": existente.id, "nombre": texto, "motivo": "ya existe"}

    elif tipo == "fecha":
        existente = db.query(models.Fecha).filter(
            models.Fecha.texto.ilike(texto)
        ).first()
        if not existente:
            obj = models.Fecha(texto=texto)
            db.add(obj)
            db.flush()
            _vincular_curada(db, texto, tipo, obj.id)
            return {"promovido": True, "tipo": tipo, "id": obj.id, "nombre": texto}
        _vincular_curada(db, texto, tipo, existente.id)
        return {"promovido": False, "tipo": tipo, "id": existente.id, "nombre": texto, "motivo": "ya existe"}

    else:
        raise HTTPException(400, f"Tipo '{tipo}' no soportado para promoción")
