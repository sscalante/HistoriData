from fastapi import Request

from app.nlp.engine import EngineNLP
from app.nlp.learning.active_learner import ActiveLearner
from app.nlp.knowledge import KnowledgeBase
from app.pipeline.orchestrator import PipelineOrchestrator


def get_pipeline(request: Request) -> PipelineOrchestrator:
    return request.app.state.pipeline


def get_engine(request: Request) -> EngineNLP:
    return request.app.state.engine


def get_kb(request: Request) -> KnowledgeBase:
    return request.app.state.kb


def get_active_learner(request: Request) -> ActiveLearner:
    return request.app.state.active_learner
