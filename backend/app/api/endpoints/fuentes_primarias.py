from fastapi import APIRouter, Depends, HTTPException, Query, Body, UploadFile, File, status
from sqlalchemy.orm import Session
from sqlalchemy import or_, func, desc
from typing import Optional, List
import json
from datetime import datetime

from app.db.session import get_session
from app.models.fuente_primaria import (
    FuentePrimaria, FragmentoFuente,
    TipoFuentePrimaria, NivelRegistro, EstadoRegistro,
    TipoFragmento, TipoRelacionFuente, TipoParticipacion,
    EstadoConservacion, NivelDesconocido,
    fuente_primaria_persona, fuente_primaria_lugar,
    fuente_primaria_institucion, fuente_primaria_concepto,
    fuente_primaria_relacion
)
from app.models.persona import Persona
from app.models.lugar import Lugar
from app.models.institucion import Institucion
from app.models.concepto import Concepto
from app.models.documento import Documento
from app.api.schemas.fuente_primaria import (
    FuentePrimariaCreate, FuentePrimariaUpdate, FuentePrimariaResponse,
    FuentePrimariaListResponse, FragmentoCreate, FragmentoResponse,
    AdjuntoCreate, AdjuntoResponse, RelacionFuenteCreate, RelacionFuenteResponse,
)
from app.api.deps import get_current_user_id
from app.services.supabase_storage import (
    upload_fuente_adjunto,
    create_fuente_adjunto_signed_url,
    delete_fuente_adjunto,
)

router = APIRouter(prefix="/api/fuentes-primarias")


def generar_codigo_interno(db: Session) -> str:
    año = datetime.now().year
    prefijo = f"FP-{año}-"
    ultimo = db.query(FuentePrimaria).filter(
        FuentePrimaria.codigo_interno.like(f"{prefijo}%")
    ).order_by(FuentePrimaria.codigo_interno.desc()).first()
    if ultimo:
        try:
            num = int(ultimo.codigo_interno.split("-")[-1]) + 1
        except ValueError:
            num = 1
    else:
        num = 1
    return f"{prefijo}{num:04d}"


def _serialize_fuente(db: Session, fuente: FuentePrimaria) -> dict:
    d = {c.name: getattr(fuente, c.name) for c in fuente.__table__.columns}
    for k, v in d.items():
        if hasattr(v, "isoformat"):
            d[k] = v.isoformat()

    # Parse JSON fields
    for campo in ["idiomas", "fragmentos_destacados", "adjuntos", "fecha_produccion_detalle"]:
        if d.get(campo) and isinstance(d[campo], str):
            try:
                d[campo] = json.loads(d[campo])
            except json.JSONDecodeError:
                d[campo] = [] if campo != "fecha_produccion_detalle" else None

    # Participantes
    participantes = []
    for row in db.execute(fuente_primaria_persona.select().where(
        fuente_primaria_persona.c.fuente_primaria_id == fuente.id
    )).fetchall():
        persona = db.query(Persona).filter(Persona.id == row.persona_id).first()
        if persona:
            participantes.append({
                "entidad_id": persona.id,
                "entidad_tipo": "persona",
                "rol": row.rol,
                "confirmacion": row.confirmacion,
                "nota_justificativa": row.nota_justificativa,
                "nombre_completo": f"{persona.nombre} {persona.apellido or ''}".strip()
            })

    for row in db.execute(fuente_primaria_lugar.select().where(
        fuente_primaria_lugar.c.fuente_primaria_id == fuente.id
    )).fetchall():
        lugar = db.query(Lugar).filter(Lugar.id == row.lugar_id).first()
        if lugar:
            participantes.append({
                "entidad_id": lugar.id,
                "entidad_tipo": "lugar",
                "rol": row.rol,
                "confirmacion": row.confirmacion,
                "nota_justificativa": row.nota_justificativa,
                "nombre_completo": lugar.nombre
            })

    for row in db.execute(fuente_primaria_institucion.select().where(
        fuente_primaria_institucion.c.fuente_primaria_id == fuente.id
    )).fetchall():
        inst = db.query(Institucion).filter(Institucion.id == row.institucion_id).first()
        if inst:
            participantes.append({
                "entidad_id": inst.id,
                "entidad_tipo": "institucion",
                "rol": row.rol,
                "confirmacion": row.confirmacion,
                "nota_justificativa": row.nota_justificativa,
                "nombre_completo": inst.nombre
            })

    for row in db.execute(fuente_primaria_concepto.select().where(
        fuente_primaria_concepto.c.fuente_primaria_id == fuente.id
    )).fetchall():
        conc = db.query(Concepto).filter(Concepto.id == row.concepto_id).first()
        if conc:
            participantes.append({
                "entidad_id": conc.id,
                "entidad_tipo": "concepto",
                "rol": row.rol,
                "nombre_completo": conc.termino
            })

    d = {c.name: getattr(fuente, c.name) for c in fuente.__table__.columns}
    for k, v in d.items():
        if hasattr(v, "isoformat"):
            d[k] = v.isoformat()

    for campo in ["idiomas", "fragmentos_destacados", "adjuntos", "fecha_produccion_detalle"]:
        if d.get(campo) and isinstance(d[campo], str):
            try:
                d[campo] = json.loads(d[campo])
            except json.JSONDecodeError:
                d[campo] = [] if campo != "fecha_produccion_detalle" else None

    d["participantes"] = participantes

    # Fragmentos
    fragmentos = db.query(FragmentoFuente).filter(
        FragmentoFuente.fuente_primaria_id == fuente.id
    ).all()
    d["fragmentos"] = [{
        "id": f.id,
        "fuente_primaria_id": f.fuente_primaria_id,
        "texto": f.texto,
        "tipo": f.tipo,
        "localizacion": f.localizacion,
        "temas": json.loads(f.temas) if f.temas else [],
        "nota_investigador": f.nota_investigador,
        "adjunto_id": f.adjunto_id,
        "created_at": f.created_at.isoformat() if f.created_at else None,
        "updated_at": f.updated_at.isoformat() if f.updated_at else None,
    } for f in fragmentos]

    # Relaciones
    relaciones = []
    for row in db.execute(fuente_primaria_relacion.select().where(
        fuente_primaria_relacion.c.fuente_origen_id == fuente.id
    )).fetchall():
        dest = db.query(FuentePrimaria).filter(FuentePrimaria.id == row.fuente_destino_id).first()
        relaciones.append({
            "fuente_origen_id": row.fuente_origen_id,
            "fuente_destino_id": row.fuente_destino_id,
            "tipo_relacion": row.tipo_relacion,
            "nota": row.nota,
            "fuente_destino_codigo": dest.codigo_interno if dest else None,
            "fuente_destino_titulo": dest.titulo_investigador or dest.titulo_original if dest else None,
        })
    d["relaciones"] = relaciones

    # Adjuntos (documentos en Supabase Storage)
    adjuntos = []
    for doc in fuente.documentos:
        preview_url = None
        if doc.ruta_archivo and doc.ruta_archivo.startswith("fuentes-primarias/"):
            # Generar signed URL para archivos en Supabase Storage
            pass  # Se genera on-demand en frontend
        
        adjuntos.append({
            "id": doc.id,
            "documento_id": doc.id,
            "nombre_archivo": doc.nombre,
            "formato": doc.formato,
            "tamano_bytes": doc.tamano_bytes,
            "descripcion": getattr(doc, 'descripcion', None),
            "autoria_credito": getattr(doc, 'autoria_credito', None),
            "condiciones_uso": getattr(doc, 'condiciones_uso', None),
            "restricciones_acceso": getattr(doc, 'restricciones_acceso', None),
            "preview_url": preview_url,
        })
    d["adjuntos"] = adjuntos

    return d


def _serialize_fuente_list(fuente: FuentePrimaria) -> dict:
    """Lightweight serialization for list views."""
    d = {c.name: getattr(fuente, c.name) for c in fuente.__table__.columns}
    for k, v in d.items():
        if hasattr(v, "isoformat"):
            d[k] = v.isoformat()
    return d


def generar_codigo_interno(db: Session) -> str:
    año = datetime.now().year
    prefijo = f"FP-{año}-"
    ultimo = db.query(FuentePrimaria).filter(
        FuentePrimaria.codigo_interno.like(f"{prefijo}%")
    ).order_by(FuentePrimaria.codigo_interno.desc()).first()
    if ultimo:
        try:
            num = int(ultimo.codigo_interno.split("-")[-1]) + 1
        except ValueError:
            num = 1
    else:
        num = 1
    return f"{prefijo}{num:04d}"


def _crearia_ciclo(db: Session, origen_id: int, destino_id: int, visitados: set = None) -> bool:
    """Verifica si agregar una relación 'forma_parte_de' de origen -> destino crearía un ciclo."""
    if visitados is None:
        visitados = set()
    if destino_id == origen_id:
        return True
    if destino_id in visitados:
        return False
    visitados.add(destino_id)
    hijos = db.execute(fuente_primaria_relacion.select().where(
        (fuente_primaria_relacion.c.fuente_origen_id == destino_id) &
        (fuente_primaria_relacion.c.tipo_relacion == "forma_parte_de")
    )).fetchall()
    for hijo in hijos:
        if _crearia_ciclo(db, origen_id, hijo.fuente_destino_id, visitados):
            return True
    return False


@router.get("", response_model=List[FuentePrimariaListResponse])
def listar_fuentes_primarias(
    search: str = Query("", max_length=200),
    tipo: Optional[str] = Query(None),
    estado: Optional[str] = Query(None),
    tema: Optional[str] = Query(None),
    fecha_desde: Optional[str] = Query(None),
    fecha_hasta: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    per_page: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_session),
    user_id: str = Depends(get_current_user_id),
):
    q = db.query(FuentePrimaria).filter(FuentePrimaria.user_id == user_id)
    if search:
        q = q.filter(or_(
            FuentePrimaria.codigo_interno.ilike(f"%{search}%"),
            FuentePrimaria.titulo_original.ilike(f"%{search}%"),
            FuentePrimaria.titulo_investigador.ilike(f"%{search}%"),
            FuentePrimaria.descripcion_breve.ilike(f"%{search}%"),
        ))
    if tipo:
        q = q.filter(FuentePrimaria.tipo_fuente == tipo)
    if estado:
        q = q.filter(FuentePrimaria.estado_registro == estado)
    if fecha_desde:
        q = q.filter(FuentePrimaria.fecha_produccion >= fecha_desde)
    if fecha_hasta:
        q = q.filter(FuentePrimaria.fecha_produccion <= fecha_hasta)

    total = q.count()
    items = q.order_by(desc(FuentePrimaria.updated_at)).offset((page - 1) * per_page).limit(per_page).all()
    return [_serialize_fuente_list(f) for f in items]


@router.get("/{fuente_id}", response_model=FuentePrimariaResponse)
def obtener_fuente_primaria(
    fuente_id: int,
    db: Session = Depends(get_session),
    user_id: str = Depends(get_current_user_id),
):
    fuente = db.query(FuentePrimaria).filter(
        FuentePrimaria.id == fuente_id,
        FuentePrimaria.user_id == user_id
    ).first()
    if not fuente:
        raise HTTPException(404, "Fuente primaria no encontrada")
    return _serialize_fuente(db, fuente)


@router.post("", response_model=FuentePrimariaResponse, status_code=201)
def crear_fuente_primaria(
    data: FuentePrimariaCreate,
    db: Session = Depends(get_session),
    user_id: str = Depends(get_current_user_id),
):
    # Generar código interno
    codigo = generar_codigo_interno(db)

    # Validaciones para borrador
    if data.estado_registro == "borrador":
        if not data.titulo_original and not data.titulo_investigador and not data.descripcion_breve:
            raise HTTPException(400, "Para guardar un borrador se requiere al menos un título o descripción")

    # Validaciones para revisado
    if data.estado_registro == "revisado":
        if not data.archivo_repositorio and not (data.fecha_produccion_detalle and data.fecha_produccion_detalle.get("expresion_original")):
            raise HTTPException(400, "Para marcar como revisado se requiere procedencia/localización o indicación explícita de fecha desconocida")

    # Crear la fuente
    data_dict = data.model_dump(exclude={
        "participantes", "fragmentos", "relaciones", "adjuntos", "fecha_produccion_detalle"
    })
    data_dict["codigo_interno"] = codigo
    data_dict["user_id"] = user_id
    data_dict["idiomas"] = json.dumps(data.idiomas, ensure_ascii=False)
    data_dict["fragmentos_destacados"] = json.dumps(data.fragmentos_destacados, ensure_ascii=False)
    if data.fecha_produccion_detalle:
        data_dict["fecha_produccion_detalle"] = json.dumps(data.fecha_produccion_detalle.model_dump(), ensure_ascii=False)

    fuente = FuentePrimaria(**data_dict)
    db.add(fuente)
    db.flush()

    # Participantes
    for p in data.participantes:
        if p.entidad_tipo == "persona":
            db.execute(fuente_primaria_persona.insert().values(
                fuente_primaria_id=fuente.id,
                persona_id=p.entidad_id,
                rol=p.rol,
                confirmacion=p.confirmacion or "sin_completar",
                nota_justificativa=p.nota_justificativa
            ))
        elif p.entidad_tipo == "lugar":
            db.execute(fuente_primaria_lugar.insert().values(
                fuente_primaria_id=fuente.id,
                lugar_id=p.entidad_id,
                rol=p.rol,
                confirmacion=p.confirmacion or "sin_completar",
                nota_justificativa=p.nota_justificativa
            ))
        elif p.entidad_tipo == "institucion":
            db.execute(fuente_primaria_institucion.insert().values(
                fuente_primaria_id=fuente.id,
                institucion_id=p.entidad_id,
                rol=p.rol,
                confirmacion=p.confirmacion or "sin_completar",
                nota_justificativa=p.nota_justificativa
            ))
        elif p.entidad_tipo == "concepto":
            db.execute(fuente_primaria_concepto.insert().values(
                fuente_primaria_id=fuente.id,
                concepto_id=p.entidad_id,
                rol=p.rol
            ))

    # Fragmentos
    for frag in data.fragmentos:
        frag_obj = FragmentoFuente(
            fuente_primaria_id=fuente.id,
            texto=frag.texto,
            tipo=frag.tipo,
            localizacion=frag.localizacion,
            temas=json.dumps(frag.temas, ensure_ascii=False),
            nota_investigador=frag.nota_investigador,
            adjunto_id=frag.adjunto_id
        )
        db.add(frag_obj)

    # Relaciones
    for rel in data.relaciones:
        if rel.fuente_destino_id == fuente.id:
            raise HTTPException(400, "No se puede relacionar una fuente consigo misma")
        if rel.tipo_relacion == "forma_parte_de":
            if _crearia_ciclo(db, fuente.id, rel.fuente_destino_id):
                raise HTTPException(400, "Esta relación crearía un ciclo en la jerarquía 'forma parte de'")

        db.execute(fuente_primaria_relacion.insert().values(
            fuente_origen_id=fuente.id,
            fuente_destino_id=rel.fuente_destino_id,
            tipo_relacion=rel.tipo_relacion,
            nota=rel.nota
        ))

    db.commit()
    db.refresh(fuente)
    return _serialize_fuente(db, fuente)


@router.put("/{fuente_id}", response_model=FuentePrimariaResponse)
def actualizar_fuente_primaria(
    fuente_id: int,
    data: FuentePrimariaUpdate,
    db: Session = Depends(get_session),
    user_id: str = Depends(get_current_user_id),
):
    fuente = db.query(FuentePrimaria).filter(
        FuentePrimaria.id == fuente_id,
        FuentePrimaria.user_id == user_id
    ).first()
    if not fuente:
        raise HTTPException(404, "Fuente primaria no encontrada")

    if data.estado_registro == "revisado":
        if not data.archivo_repositorio and not (data.fecha_produccion_detalle and data.fecha_produccion_detalle.get("expresion_original")):
            raise HTTPException(400, "Para marcar como revisado se requiere procedencia/localización o indicación explícita de fecha desconocida")

    data_dict = data.model_dump(exclude={
        "participantes", "fragmentos", "relaciones", "adjuntos", "fecha_produccion_detalle"
    }, exclude_unset=True)
    for key, val in data_dict.items():
        if key in ["idiomas", "fragmentos_destacados"]:
            setattr(fuente, key, json.dumps(val, ensure_ascii=False))
        elif key == "fecha_produccion_detalle" and val is not None:
            setattr(fuente, key, json.dumps(val.model_dump(), ensure_ascii=False))
        else:
            setattr(fuente, key, val)

    if data.participantes is not None:
        db.execute(fuente_primaria_persona.delete().where(
            fuente_primaria_persona.c.fuente_primaria_id == fuente.id
        ))
        db.execute(fuente_primaria_lugar.delete().where(
            fuente_primaria_lugar.c.fuente_primaria_id == fuente.id
        ))
        db.execute(fuente_primaria_institucion.delete().where(
            fuente_primaria_institucion.c.fuente_primaria_id == fuente.id
        ))
        db.execute(fuente_primaria_concepto.delete().where(
            fuente_primaria_concepto.c.fuente_primaria_id == fuente.id
        ))
        for p in data.participantes:
            if p.entidad_tipo == "persona":
                db.execute(fuente_primaria_persona.insert().values(
                    fuente_primaria_id=fuente.id,
                    persona_id=p.entidad_id,
                    rol=p.rol,
                    confirmacion=p.confirmacion or "sin_completar",
                    nota_justificativa=p.nota_justificativa
                ))
            elif p.entidad_tipo == "lugar":
                db.execute(fuente_primaria_lugar.insert().values(
                    fuente_primaria_id=fuente.id,
                    lugar_id=p.entidad_id,
                    rol=p.rol,
                    confirmacion=p.confirmacion or "sin_completar",
                    nota_justificativa=p.nota_justificativa
                ))
            elif p.entidad_tipo == "institucion":
                db.execute(fuente_primaria_institucion.insert().values(
                    fuente_primaria_id=fuente.id,
                    institucion_id=p.entidad_id,
                    rol=p.rol,
                    confirmacion=p.confirmacion or "sin_completar",
                    nota_justificativa=p.nota_justificativa
                ))
            elif p.entidad_tipo == "concepto":
                db.execute(fuente_primaria_concepto.insert().values(
                    fuente_primaria_id=fuente.id,
                    concepto_id=p.entidad_id,
                    rol=p.rol
                ))

    if data.fragmentos is not None:
        db.query(FragmentoFuente).filter(
            FragmentoFuente.fuente_primaria_id == fuente.id
        ).delete()
        for frag in data.fragmentos:
            frag_obj = FragmentoFuente(
                fuente_primaria_id=fuente.id,
                texto=frag.texto,
                tipo=frag.tipo,
                localizacion=frag.localizacion,
                temas=json.dumps(frag.temas, ensure_ascii=False),
                nota_investigador=frag.nota_investigador,
                adjunto_id=frag.adjunto_id
            )
            db.add(frag_obj)

    if data.relaciones is not None:
        db.execute(fuente_primaria_relacion.delete().where(
            fuente_primaria_relacion.c.fuente_origen_id == fuente.id
        ))
        for rel in data.relaciones:
            if rel.fuente_destino_id == fuente.id:
                raise HTTPException(400, "No se puede relacionar una fuente consigo misma")
            if rel.tipo_relacion == "forma_parte_de":
                if _crearia_ciclo(db, fuente.id, rel.fuente_destino_id):
                    raise HTTPException(400, "Esta relación crearía un ciclo en la jerarquía 'forma parte de'")

            db.execute(fuente_primaria_relacion.insert().values(
                fuente_origen_id=fuente.id,
                fuente_destino_id=rel.fuente_destino_id,
                tipo_relacion=rel.tipo_relacion,
                nota=rel.nota
            ))

    db.commit()
    db.refresh(fuente)
    return _serialize_fuente(db, fuente)


@router.delete("/{fuente_id}", status_code=204)
def eliminar_fuente_primaria(
    fuente_id: int,
    db: Session = Depends(get_session),
    user_id: str = Depends(get_current_user_id),
):
    fuente = db.query(FuentePrimaria).filter(
        FuentePrimaria.id == fuente_id,
        FuentePrimaria.user_id == user_id
    ).first()
    if not fuente:
        raise HTTPException(404, "Fuente primaria no encontrada")
    db.delete(fuente)
    db.commit()


@router.get("/buscar/entidades")
def buscar_entidades_para_autocompletar(
    q: str = Query(..., min_length=2, max_length=100),
    tipo: str = Query("persona"),
    limit: int = Query(20, ge=1, le=50),
    db: Session = Depends(get_session),
):
    modelo_map = {
        "persona": Persona,
        "lugar": Lugar,
        "institucion": Institucion,
        "concepto": Concepto,
    }
    if tipo not in modelo_map:
        raise HTTPException(400, "Tipo de entidad no válido")

    Modelo = modelo_map[tipo]
    campo_nombre = {
        "persona": Persona.nombre,
        "lugar": Lugar.nombre,
        "institucion": Institucion.nombre,
        "concepto": Concepto.termino,
    }[tipo]

    items = db.query(Modelo).filter(campo_nombre.ilike(f"%{q}%")).limit(limit).all()
    return [{"id": e.id, "nombre": str(getattr(e, campo_nombre.key, e.id))} for e in items]


@router.get("/buscar/fuentes")
def buscar_fuentes_para_relacion(
    q: str = Query(..., min_length=2, max_length=100),
    excluir_id: Optional[int] = Query(None),
    limit: int = Query(20, ge=1, le=50),
    db: Session = Depends(get_session),
    user_id: str = Depends(get_current_user_id),
):
    query = db.query(FuentePrimaria).filter(
        FuentePrimaria.user_id == user_id,
        or_(
            FuentePrimaria.codigo_interno.ilike(f"%{q}%"),
            FuentePrimaria.titulo_original.ilike(f"%{q}%"),
            FuentePrimaria.titulo_investigador.ilike(f"%{q}%"),
        )
    )
    if excluir_id:
        query = query.filter(FuentePrimaria.id != excluir_id)
    items = query.limit(limit).all()
    return [{"id": f.id, "codigo": f.codigo_interno, "titulo": f.titulo_investigador or f.titulo_original} for f in items]


@router.post("/{fuente_id}/fragmentos", response_model=FragmentoResponse, status_code=201)
def agregar_fragmento(
    fuente_id: int,
    data: FragmentoCreate,
    db: Session = Depends(get_session),
    user_id: str = Depends(get_current_user_id),
):
    fuente = db.query(FuentePrimaria).filter(
        FuentePrimaria.id == fuente_id,
        FuentePrimaria.user_id == user_id
    ).first()
    if not fuente:
        raise HTTPException(404, "Fuente primaria no encontrada")
    frag = FragmentoFuente(
        fuente_primaria_id=fuente_id,
        texto=data.texto,
        tipo=data.tipo,
        localizacion=data.localizacion,
        temas=json.dumps(data.temas, ensure_ascii=False),
        nota_investigador=data.nota_investigador,
        adjunto_id=data.adjunto_id
    )
    db.add(frag)
    db.commit()
    db.refresh(frag)
    return frag


@router.put("/fragmentos/{fragmento_id}", response_model=FragmentoResponse)
def actualizar_fragmento(
    fragmento_id: int,
    data: FragmentoCreate,
    db: Session = Depends(get_session),
    user_id: str = Depends(get_current_user_id),
):
    frag = db.query(FragmentoFuente).join(FuentePrimaria).filter(
        FragmentoFuente.id == fragmento_id,
        FuentePrimaria.user_id == user_id
    ).first()
    if not frag:
        raise HTTPException(404, "Fragmento no encontrado")
    for key, val in data.model_dump(exclude_unset=True).items():
        if key == "temas":
            setattr(frag, key, json.dumps(val, ensure_ascii=False))
        else:
            setattr(frag, key, val)
    db.commit()
    db.refresh(frag)
    return frag


@router.delete("/fragmentos/{fragmento_id}", status_code=204)
def eliminar_fragmento(
    fragmento_id: int,
    db: Session = Depends(get_session),
    user_id: str = Depends(get_current_user_id),
):
    frag = db.query(FragmentoFuente).join(FuentePrimaria).filter(
        FragmentoFuente.id == fragmento_id,
        FuentePrimaria.user_id == user_id
    ).first()
    if not frag:
        raise HTTPException(404, "Fragmento no encontrado")
    db.delete(frag)
    db.commit()


@router.post("/{fuente_id}/adjuntos", status_code=201)
async def subir_adjunto(
    fuente_id: int,
    archivo: UploadFile = File(...),
    descripcion: str = "",
    autoria_credito: str = "",
    condiciones_uso: str = "",
    restricciones_acceso: str = "",
    db: Session = Depends(get_session),
    user_id: str = Depends(get_current_user_id),
):
    fuente = db.query(FuentePrimaria).filter(
        FuentePrimaria.id == fuente_id,
        FuentePrimaria.user_id == user_id
    ).first()
    if not fuente:
        raise HTTPException(404, "Fuente primaria no encontrada")

    contenido = await archivo.read()
    content_type = archivo.content_type or "application/octet-stream"

    # Subir a Supabase Storage
    storage_result = await upload_fuente_adjunto(
        user_id=user_id,
        fuente_id=fuente_id,
        file_content=contenido,
        filename=archivo.filename,
        content_type=content_type
    )

    # Crear registro en Documento
    doc = Documento(
        nombre=archivo.filename,
        ruta_archivo=storage_result["path"],  # Path en Supabase Storage
        fuente_primaria_id=fuente_id,
        contenido_texto="",
        procesado=False,
        formato=archivo.filename.split(".")[-1] if "." in archivo.filename else None,
        tamano_bytes=len(contenido),
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)

    return {
        "id": doc.id,
        "documento_id": doc.id,
        "nombre_archivo": doc.nombre,
        "formato": doc.formato,
        "tamano_bytes": doc.tamano_bytes,
        "descripcion": descripcion,
        "autoria_credito": autoria_credito,
        "condiciones_uso": condiciones_uso,
        "restricciones_acceso": restricciones_acceso,
        "storage_path": storage_result["path"],
        "storage_bucket": storage_result["bucket"],
    }


@router.get("/{fuente_id}/adjuntos/{documento_id}/signed-url")
async def obtener_signed_url_adjunto(
    fuente_id: int,
    documento_id: int,
    expires_in: int = Query(3600, ge=60, le=86400),
    db: Session = Depends(get_session),
    user_id: str = Depends(get_current_user_id),
):
    """Genera una signed URL temporal para descargar/ver un adjunto."""
    doc = db.query(Documento).filter(
        Documento.id == documento_id,
        Documento.fuente_primaria_id == fuente_id
    ).first()
    if not doc:
        raise HTTPException(404, "Adjunto no encontrado")
    
    # Verificar que la fuente pertenece al usuario
    fuente = db.query(FuentePrimaria).filter(
        FuentePrimaria.id == fuente_id,
        FuentePrimaria.user_id == user_id
    ).first()
    if not fuente:
        raise HTTPException(404, "Fuente primaria no encontrada")

    if not doc.ruta_archivo:
        raise HTTPException(404, "Archivo no encontrado en storage")

    signed_url = await create_fuente_adjunto_signed_url(
        bucket="fuentes-primarias",
        path=doc.ruta_archivo,
        expires_in=expires_in
    )
    
    return {"signed_url": signed_url, "expires_in": expires_in}


@router.delete("/{fuente_id}/adjuntos/{documento_id}", status_code=204)
async def eliminar_adjunto(
    fuente_id: int,
    documento_id: int,
    db: Session = Depends(get_session),
    user_id: str = Depends(get_current_user_id),
):
    doc = db.query(Documento).filter(
        Documento.id == documento_id,
        Documento.fuente_primaria_id == fuente_id
    ).first()
    if not doc:
        raise HTTPException(404, "Adjunto no encontrado")
    
    # Verificar que la fuente pertenece al usuario
    fuente = db.query(FuentePrimaria).filter(
        FuentePrimaria.id == fuente_id,
        FuentePrimaria.user_id == user_id
    ).first()
    if not fuente:
        raise HTTPException(404, "Fuente primaria no encontrada")

    # Eliminar de Supabase Storage
    if doc.ruta_archivo:
        await delete_fuente_adjunto("fuentes-primarias", doc.ruta_archivo)
    
    db.delete(doc)
    db.commit()


@router.get("/buscar/entidades")
def buscar_entidades_para_autocompletar(
    q: str = Query(..., min_length=2, max_length=100),
    tipo: str = Query("persona"),
    limit: int = Query(20, ge=1, le=50),
    db: Session = Depends(get_session),
):
    modelo_map = {
        "persona": Persona,
        "lugar": Lugar,
        "institucion": Institucion,
        "concepto": Concepto,
    }
    if tipo not in modelo_map:
        raise HTTPException(400, "Tipo de entidad no válido")

    Modelo = modelo_map[tipo]
    campo_nombre = {
        "persona": Persona.nombre,
        "lugar": Lugar.nombre,
        "institucion": Institucion.nombre,
        "concepto": Concepto.termino,
    }[tipo]

    items = db.query(Modelo).filter(campo_nombre.ilike(f"%{q}%")).limit(limit).all()
    return [{"id": e.id, "nombre": str(getattr(e, campo_nombre.key, e.id))} for e in items]


@router.get("/buscar/fuentes")
def buscar_fuentes_para_relacion(
    q: str = Query(..., min_length=2, max_length=100),
    excluir_id: Optional[int] = Query(None),
    limit: int = Query(20, ge=1, le=50),
    db: Session = Depends(get_session),
    user_id: str = Depends(get_current_user_id),
):
    query = db.query(FuentePrimaria).filter(
        FuentePrimaria.user_id == user_id,
        or_(
            FuentePrimaria.codigo_interno.ilike(f"%{q}%"),
            FuentePrimaria.titulo_original.ilike(f"%{q}%"),
            FuentePrimaria.titulo_investigador.ilike(f"%{q}%"),
        )
    )
    if excluir_id:
        query = query.filter(FuentePrimaria.id != excluir_id)
    items = query.limit(limit).all()
    return [{"id": f.id, "codigo": f.codigo_interno, "titulo": f.titulo_investigador or f.titulo_original} for f in items]


@router.post("/{fuente_id}/fragmentos", response_model=FragmentoResponse, status_code=201)
def agregar_fragmento(
    fuente_id: int,
    data: FragmentoCreate,
    db: Session = Depends(get_session),
    user_id: str = Depends(get_current_user_id),
):
    fuente = db.query(FuentePrimaria).filter(
        FuentePrimaria.id == fuente_id,
        FuentePrimaria.user_id == user_id
    ).first()
    if not fuente:
        raise HTTPException(404, "Fuente primaria no encontrada")
    frag = FragmentoFuente(
        fuente_primaria_id=fuente_id,
        texto=data.texto,
        tipo=data.tipo,
        localizacion=data.localizacion,
        temas=json.dumps(data.temas, ensure_ascii=False),
        nota_investigador=data.nota_investigador,
        adjunto_id=data.adjunto_id
    )
    db.add(frag)
    db.commit()
    db.refresh(frag)
    return frag


@router.put("/fragmentos/{fragmento_id}", response_model=FragmentoResponse)
def actualizar_fragmento(
    fragmento_id: int,
    data: FragmentoCreate,
    db: Session = Depends(get_session),
    user_id: str = Depends(get_current_user_id),
):
    frag = db.query(FragmentoFuente).join(FuentePrimaria).filter(
        FragmentoFuente.id == fragmento_id,
        FuentePrimaria.user_id == user_id
    ).first()
    if not frag:
        raise HTTPException(404, "Fragmento no encontrado")
    for key, val in data.model_dump(exclude_unset=True).items():
        if key == "temas":
            setattr(frag, key, json.dumps(val, ensure_ascii=False))
        else:
            setattr(frag, key, val)
    db.commit()
    db.refresh(frag)
    return frag


@router.delete("/fragmentos/{fragmento_id}", status_code=204)
def eliminar_fragmento(
    fragmento_id: int,
    db: Session = Depends(get_session),
    user_id: str = Depends(get_current_user_id),
):
    frag = db.query(FragmentoFuente).join(FuentePrimaria).filter(
        FragmentoFuente.id == fragmento_id,
        FuentePrimaria.user_id == user_id
    ).first()
    if not frag:
        raise HTTPException(404, "Fragmento no encontrado")
    db.delete(frag)
    db.commit()


@router.get("/buscar/entidades")
def buscar_entidades_para_autocompletar(
    q: str = Query(..., min_length=2, max_length=100),
    tipo: str = Query("persona"),
    limit: int = Query(20, ge=1, le=50),
    db: Session = Depends(get_session),
):
    modelo_map = {
        "persona": Persona,
        "lugar": Lugar,
        "institucion": Institucion,
        "concepto": Concepto,
    }
    if tipo not in modelo_map:
        raise HTTPException(400, "Tipo de entidad no válido")

    Modelo = modelo_map[tipo]
    campo_nombre = {
        "persona": Persona.nombre,
        "lugar": Lugar.nombre,
        "institucion": Institucion.nombre,
        "concepto": Concepto.termino,
    }[tipo]

    items = db.query(Modelo).filter(campo_nombre.ilike(f"%{q}%")).limit(limit).all()
    return [{"id": e.id, "nombre": str(getattr(e, campo_nombre.key, e.id))} for e in items]


@router.get("/buscar/fuentes")
def buscar_fuentes_para_relacion(
    q: str = Query(..., min_length=2, max_length=100),
    excluir_id: Optional[int] = Query(None),
    limit: int = Query(20, ge=1, le=50),
    db: Session = Depends(get_session),
    user_id: str = Depends(get_current_user_id),
):
    query = db.query(FuentePrimaria).filter(
        FuentePrimaria.user_id == user_id,
        or_(
            FuentePrimaria.codigo_interno.ilike(f"%{q}%"),
            FuentePrimaria.titulo_original.ilike(f"%{q}%"),
            FuentePrimaria.titulo_investigador.ilike(f"%{q}%"),
        )
    )
    if excluir_id:
        query = query.filter(FuentePrimaria.id != excluir_id)
    items = query.limit(limit).all()
    return [{"id": f.id, "codigo": f.codigo_interno, "titulo": f.titulo_investigador or f.titulo_original} for f in items]


@router.post("/{fuente_id}/fragmentos", response_model=FragmentoResponse, status_code=201)
def agregar_fragmento(
    fuente_id: int,
    data: FragmentoCreate,
    db: Session = Depends(get_session),
    user_id: str = Depends(get_current_user_id),
):
    fuente = db.query(FuentePrimaria).filter(
        FuentePrimaria.id == fuente_id,
        FuentePrimaria.user_id == user_id
    ).first()
    if not fuente:
        raise HTTPException(404, "Fuente primaria no encontrada")
    frag = FragmentoFuente(
        fuente_primaria_id=fuente_id,
        texto=data.texto,
        tipo=data.tipo,
        localizacion=data.localizacion,
        temas=json.dumps(data.temas, ensure_ascii=False),
        nota_investigador=data.nota_investigador,
        adjunto_id=data.adjunto_id
    )
    db.add(frag)
    db.commit()
    db.refresh(frag)
    return frag


@router.put("/fragmentos/{fragmento_id}", response_model=FragmentoResponse)
def actualizar_fragmento(
    fragmento_id: int,
    data: FragmentoCreate,
    db: Session = Depends(get_session),
    user_id: str = Depends(get_current_user_id),
):
    frag = db.query(FragmentoFuente).join(FuentePrimaria).filter(
        FragmentoFuente.id == fragmento_id,
        FuentePrimaria.user_id == user_id
    ).first()
    if not frag:
        raise HTTPException(404, "Fragmento no encontrado")
    for key, val in data.model_dump(exclude_unset=True).items():
        if key == "temas":
            setattr(frag, key, json.dumps(val, ensure_ascii=False))
        else:
            setattr(frag, key, val)
    db.commit()
    db.refresh(frag)
    return frag


@router.delete("/fragmentos/{fragmento_id}", status_code=204)
def eliminar_fragmento(
    fragmento_id: int,
    db: Session = Depends(get_session),
    user_id: str = Depends(get_current_user_id),
):
    frag = db.query(FragmentoFuente).join(FuentePrimaria).filter(
        FragmentoFuente.id == fragmento_id,
        FuentePrimaria.user_id == user_id
    ).first()
    if not frag:
        raise HTTPException(404, "Fragmento no encontrado")
    db.delete(frag)
    db.commit()


from datetime import datetime