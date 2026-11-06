from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from pydantic import BaseModel
from typing import Optional
from datetime import datetime

from app.db.session import get_session
from app.models.proyecto import Proyecto
from app.models.documento import Documento
from app.api.deps import get_current_user_id

router = APIRouter(prefix="/api/proyectos")


class ProyectoCreate(BaseModel):
    nombre: str
    descripcion: Optional[str] = ""
    tema: Optional[str] = ""
    periodo: Optional[str] = ""
    region: Optional[str] = ""
    idiomas_fuente: Optional[str] = ""
    notas: Optional[str] = ""


class ProyectoResponse(BaseModel):
    id: int
    nombre: str
    descripcion: str
    tema: str
    periodo: str
    region: str
    idiomas_fuente: str
    notas: str
    creado: Optional[datetime] = None
    actualizado: Optional[datetime] = None
    documentos_count: int = 0

    class Config:
        from_attributes = True


@router.get("/")
def listar_proyectos(
    db: Session = Depends(get_session),
    user_id: str = Depends(get_current_user_id),
):
    rows = (
        db.query(
            Proyecto,
            func.count(Documento.id).label("documentos_count"),
        )
        .outerjoin(Documento, Documento.proyecto_id == Proyecto.id)
        .group_by(Proyecto.id)
        .order_by(Proyecto.creado.desc())
        .all()
    )
    resultado = []
    for p, count in rows:
        resultado.append({
            "id": p.id,
            "nombre": p.nombre,
            "descripcion": p.descripcion,
            "tema": p.tema,
            "periodo": p.periodo,
            "region": p.region,
            "idiomas_fuente": p.idiomas_fuente,
            "notas": p.notas,
            "creado": str(p.creado) if p.creado else None,
            "actualizado": str(p.actualizado) if p.actualizado else None,
            "documentos_count": count or 0,
        })
    return resultado


@router.post("/")
def crear_proyecto(
    body: ProyectoCreate,
    db: Session = Depends(get_session),
    user_id: str = Depends(get_current_user_id),
):
    proyecto = Proyecto(
        nombre=body.nombre,
        descripcion=body.descripcion,
        tema=body.tema,
        periodo=body.periodo,
        region=body.region,
        idiomas_fuente=body.idiomas_fuente,
        notas=body.notas,
    )
    db.add(proyecto)
    db.commit()
    db.refresh(proyecto)
    return {"id": proyecto.id, "nombre": proyecto.nombre, "mensaje": "Proyecto creado"}


@router.get("/{proyecto_id}")
def obtener_proyecto(
    proyecto_id: int,
    db: Session = Depends(get_session),
    user_id: str = Depends(get_current_user_id),
):
    proyecto = db.query(Proyecto).filter(Proyecto.id == proyecto_id).first()
    if not proyecto:
        raise HTTPException(404, "Proyecto no encontrado")
    docs = db.query(Documento).filter(Documento.proyecto_id == proyecto_id).all()
    return {
        "id": proyecto.id,
        "nombre": proyecto.nombre,
        "descripcion": proyecto.descripcion,
        "tema": proyecto.tema,
        "periodo": proyecto.periodo,
        "region": proyecto.region,
        "idiomas_fuente": proyecto.idiomas_fuente,
        "notas": proyecto.notas,
        "creado": str(proyecto.creado) if proyecto.creado else None,
        "documentos": [{"id": d.id, "nombre": d.nombre, "procesado": d.procesado} for d in docs],
    }


@router.put("/{proyecto_id}")
def actualizar_proyecto(
    proyecto_id: int,
    body: ProyectoCreate,
    db: Session = Depends(get_session),
    user_id: str = Depends(get_current_user_id),
):
    proyecto = db.query(Proyecto).filter(Proyecto.id == proyecto_id).first()
    if not proyecto:
        raise HTTPException(404, "Proyecto no encontrado")
    for campo, valor in body.model_dump().items():
        setattr(proyecto, campo, valor)
    db.commit()
    return {"mensaje": "Proyecto actualizado"}


@router.delete("/{proyecto_id}")
def eliminar_proyecto(
    proyecto_id: int,
    db: Session = Depends(get_session),
    user_id: str = Depends(get_current_user_id),
):
    proyecto = db.query(Proyecto).filter(Proyecto.id == proyecto_id).first()
    if not proyecto:
        raise HTTPException(404, "Proyecto no encontrado")
    db.query(Documento).filter(Documento.proyecto_id == proyecto_id).update({"proyecto_id": None})
    db.delete(proyecto)
    db.commit()
    return {"mensaje": "Proyecto eliminado"}


@router.post("/{proyecto_id}/asignar-documento/{documento_id}")
def asignar_documento(
    proyecto_id: int,
    documento_id: int,
    db: Session = Depends(get_session),
    user_id: str = Depends(get_current_user_id),
):
    proyecto = db.query(Proyecto).filter(Proyecto.id == proyecto_id).first()
    if not proyecto:
        raise HTTPException(404, "Proyecto no encontrado")
    doc = db.query(Documento).filter(
        Documento.id == documento_id,
        Documento.user_id == user_id,
    ).first()
    if not doc:
        raise HTTPException(404, "Documento no encontrado")
    doc.proyecto_id = proyecto_id
    db.commit()
    return {"mensaje": f"Documento {documento_id} asignado al proyecto {proyecto_id}"}
