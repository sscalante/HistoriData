import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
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

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:4173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(crud_router)
app.include_router(import_router)
app.include_router(analytics_router)
app.include_router(entidades_router)
app.include_router(proyectos_router)
app.include_router(export_router)
app.include_router(fuentes_primarias_router)
