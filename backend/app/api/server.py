import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.config import PROJECT_NAME, VERSION
from app.api.endpoints.importacion import router as import_router
from app.api.endpoints.analytics import router as analytics_router
from app.api.endpoints.crud import router as crud_router
from app.api.endpoints.entidades_extraidas import router as entidades_router
from app.api.endpoints.proyectos import router as proyectos_router
from app.api.endpoints.exportacion import router as export_router
from app.api.endpoints.fuentes_primarias import router as fuentes_primarias_router
from app.db.session import init_db
from app.nlp.engine import engine
from app.nlp.knowledge import kb
from app.nlp.learning.active_learner import active_learner
from app.pipeline.orchestrator import pipeline

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()

    app.state.kb = kb
    app.state.engine = engine
    app.state.active_learner = active_learner
    app.state.pipeline = pipeline

    try:
        import spacy
        nlp = spacy.load("es_core_news_sm")
        engine.set_modelo_spacy(nlp)
        logger.info("Modelo spaCy es_core_news_sm cargado y conectado al extractor híbrido")
    except Exception as e:
        logger.warning("No se pudo cargar modelo spaCy: %s. El extractor funciona solo con reglas.", e)

    yield


app = FastAPI(title=PROJECT_NAME, version=VERSION, lifespan=lifespan)

# Configuración CORS - Orígenes permitidos para desarrollo y producción
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:4173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
)

# Configuración de límites de petición
# Tamaño máximo de upload: 50MB (ajustable según necesidad)
MAX_UPLOAD_SIZE = 50 * 1024 * 1024  # 50 MB


@app.middleware("http")
async def limit_request_size(request, call_next):
    """Middleware para limitar el tamaño de las subidas de archivo."""
    content_length = request.headers.get("Content-Length")
    if content_length is not None:
        size = int(content_length)
        if size > MAX_UPLOAD_SIZE:
            raise HTTPException(
                status_code=413,
                detail=f"El archivo es demasiado grande. Tamaño máximo: {MAX_UPLOAD_SIZE // (1024 * 1024)}MB"
            )
    response = await call_next(request)
    return response


app.include_router(crud_router)
app.include_router(import_router)
app.include_router(analytics_router)
app.include_router(entidades_router)
app.include_router(proyectos_router)
app.include_router(export_router)
app.include_router(fuentes_primarias_router)