from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from pathlib import Path
from datetime import datetime

from app.config import DATA_PATH
from app.db.session import get_session
from app.api.schemas.feedback import FeedbackCreate
from app.api.dependencies import get_pipeline, get_active_learner
from app.pipeline.orchestrator import PipelineOrchestrator
from app.nlp.learning.active_learner import ActiveLearner
from app.services.docx_service import DocxToJson

router = APIRouter(prefix="/api")


@router.get("/health")
def health():
    return {"status": "ok", "project": "HistoriData", "version": "0.3"}


EXTENSIONES_PERMITIDAS = (".doc", ".docx", ".txt", ".json", ".pdf", ".md", ".pptx", ".xlsx", ".html", ".htm")


@router.post("/upload")
@router.post("/upload/")
async def upload_documento(file: UploadFile = File(...)):
    ext = Path(file.filename).suffix.lower()
    if ext not in EXTENSIONES_PERMITIDAS:
        raise HTTPException(400, detail="Formato no soportado. Permitidos: " + ", ".join(EXTENSIONES_PERMITIDAS))

    ruta = DATA_PATH / "uploads" / file.filename
    ruta.parent.mkdir(parents=True, exist_ok=True)
    contenido = await file.read()
    with open(str(ruta), "wb") as f:
        f.write(contenido)

    from app.models import Documento
    session = next(get_session())
    try:
        doc = Documento(
            nombre=file.filename,
            ruta_archivo=str(ruta),
            contenido_texto="",
            procesado=False,
        )
        session.add(doc)
        session.commit()
        session.refresh(doc)
        return {"id": doc.id, "nombre": doc.nombre, "ruta": doc.ruta_archivo}
    finally:
        session.close()


@router.post("/procesar/{documento_id}")
def procesar_documento(documento_id: int, pipeline: PipelineOrchestrator = Depends(get_pipeline)):
    resultado = pipeline.procesar_documento(documento_id)
    if not resultado["exito"]:
        raise HTTPException(500, resultado.get("error", "Error desconocido"))
    return resultado


@router.post("/procesar-texto/")
def procesar_texto(body: dict, pipeline: PipelineOrchestrator = Depends(get_pipeline)):
    texto = body.get("texto", "")
    if not texto.strip():
        raise HTTPException(400, "Texto vacío")
    resultado = pipeline.procesar_texto_directo(texto)
    return resultado


@router.post("/docx-to-json")
async def docx_a_json(archivo: UploadFile = File(...)):
    ext = Path(archivo.filename).suffix.lower()
    if ext != ".docx":
        raise HTTPException(400, "Solo archivos .docx")

    ruta = DATA_PATH / "uploads" / archivo.filename
    ruta.parent.mkdir(parents=True, exist_ok=True)
    contenido = await archivo.read()
    with open(str(ruta), "wb") as f:
        f.write(contenido)

    conversor = DocxToJson()
    return conversor.procesar(str(ruta))


@router.get("/archivos")
def listar_archivos(db: Session = Depends(get_session)):
    import app.models as models
    upload_dir = DATA_PATH / "uploads"
    archivos = []
    for f in sorted(upload_dir.iterdir(), key=lambda p: p.stat().st_mtime, reverse=True):
        if not f.is_file():
            continue
        st = f.stat()
        doc = db.query(models.Documento).filter(models.Documento.ruta_archivo == str(f)).first()
        archivos.append({
            "nombre": f.name,
            "tamano": st.st_size,
            "modificado": datetime.fromtimestamp(st.st_mtime).isoformat(),
            "documento_id": doc.id if doc else None,
            "procesado": doc.procesado if doc else False,
        })
    return archivos


@router.delete("/archivos/{filename}")
def eliminar_archivo(filename: str, db: Session = Depends(get_session)):
    ruta = DATA_PATH / "uploads" / filename
    if not ruta.exists():
        raise HTTPException(404, "Archivo no encontrado")
    ruta.unlink()
    return {"eliminado": filename}


@router.post("/feedback/{documento_id}")
def recibir_feedback(
    documento_id: int,
    body: FeedbackCreate,
    db: Session = Depends(get_session),
    active_learner: ActiveLearner = Depends(get_active_learner),
):
    from app.models import Documento
    doc = db.query(Documento).filter(Documento.id == documento_id).first()
    if not doc:
        raise HTTPException(404, "Documento no encontrado")
    active_learner.registrar_correccion(documento_id, body.texto, body.accion, body.entity)
    return {"exito": True}


@router.get("/feedback/stats")
def feedback_stats(active_learner: ActiveLearner = Depends(get_active_learner)):
    return active_learner.obtener_estadisticas()


@router.get("/lotes")
def listar_lotes(db: Session = Depends(get_session)):
    from app.models import Documento
    docs = db.query(Documento).order_by(Documento.creado.desc()).limit(20).all()
    return [{"id": d.id, "nombre": d.nombre, "procesado": d.procesado, "creado": str(d.creado)} for d in docs]


@router.get("/kb/modulos")
def listar_modulos_kb():
    from app.nlp.knowledge import kb as kb_instance
    return kb_instance.listar_modulos_disponibles()


@router.post("/kb/modulos/{nombre}")
def activar_modulo_kb(nombre: str):
    from app.nlp.knowledge import kb as kb_instance
    exito = kb_instance.cargar_modulo(nombre)
    if not exito:
        raise HTTPException(404, f"Módulo '{nombre}' no encontrado")
    return {"exito": True, "mensaje": f"Módulo '{nombre}' activado"}


@router.post("/kb/recargar")
def recargar_kb():
    from app.nlp.knowledge import kb as kb_instance
    kb_instance.recargar()
    return {"exito": True, "mensaje": "Base de conocimiento recargada"}


@router.get("/kb/info")
def info_kb():
    from app.nlp.knowledge import kb as kb_instance
    data = kb_instance._cargar()
    return {
        "tratamientos": len(data.get("tratamientos", [])),
        "cargos": len(data.get("cargos", {})),
        "personas_conocidas": len(data.get("personas_conocidas", {})),
        "lugares": len(data.get("lugares", {})),
        "instituciones": len(data.get("instituciones", {})),
        "eventos_historicos": len(data.get("eventos_historicos", [])),
        "conceptos_historicos": len(data.get("conceptos_historicos", [])),
        "modulos_activos": kb_instance._modulos_activos,
    }
