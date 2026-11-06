"""Endpoints de analítica FastAPI.

Conecta las funciones de servicio de AnalyticsService a los endpoints
de la aplicación FastAPI.
"""

from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.session import get_session
from app.services.analytics_service import AnalyticsService
from app.api.deps import get_current_user_id

router = APIRouter(prefix="/api/analytics", tags=["analytics"])


@router.get("/metricas-ingesta-ocr")
def metricas_ingesta_ocr(
    fuente_primaria_id: Optional[int] = Query(None, description="ID de la fuente primaria para filtrar"),
    session: Session = Depends(get_session),
    user_id: str = Depends(get_current_user_id),
):
    """Métricas de ingesta y calidad de OCR.
    
    Returns:
        Dict con total de documentos, porcentaje con OCR, tamaños promedio, etc.
    """
    service = AnalyticsService(session)
    return service.metricas_ingesta_ocr(fuente_primaria_id)


@router.get("/distribucion-historiografica")
def distribucion_historiografica(
    fuente_primaria_id: Optional[int] = Query(None, description="Filtrar por fuente primaria"),
    año_inicio: Optional[int] = Query(None, description="Año inicial de filtrado"),
    año_fin: Optional[int] = Query(None, description="Año final de filtrado"),
    session: Session = Depends(get_session),
    user_id: str = Depends(get_current_user_id),
):
    """Distribución historiográfica de documentos.
    
    Returns distribución por fondo, serie y año.
    """
    service = AnalyticsService(session)
    return service.distribucion_historiografica(fuente_primaria_id, año_inicio, año_fin)


@router.get("/top-entidades-coocurrentes")
def top_entidades_coocurrentes(
    fuente_primaria_id: Optional[int] = Query(None, description="Filtrar por fuente primaria"),
    limite: int = Query(30, ge=1, le=200, description="Número máximo de enlaces"),
    tipo: Optional[str] = Query(None, description="Filtrar por tipo de entidad (persona, lugar, etc.)"),
    session: Session = Depends(get_session),
    user_id: str = Depends(get_current_user_id),
):
    """Top de entidades co-ocurrentes.
    
    Returns nodos y enlaces para red de co-ocurrencia.
    """
    service = AnalyticsService(session)
    return service.top_entidades_coocurrentes(fuente_primaria_id, limite, tipo)


@router.get("/top-entidades")
def top_entidades(
    limite: int = Query(20, ge=1, le=100, description="Número máximo de entidades"),
    tipo: Optional[str] = Query(None, description="Filtrar por tipo de entidad"),
    fuente_primaria_id: Optional[int] = Query(None, description="Filtrar por fuente primaria"),
    session: Session = Depends(get_session),
    user_id: str = Depends(get_current_user_id),
):
    """Top de entidades extraídas por frecuencia.
    
    Returns lista de (tipo, nombre, frecuencia) ordenados por frecuencia.
    """
    service = AnalyticsService(session)
    return service.top_entidades_por_fuente(limite, tipo, fuente_primaria_id)


@router.get("/distribucion-campo-historiografico")
def distribucion_campo_historiografico(
    fuente_primaria_id: Optional[int] = Query(None, description="Filtrar por fuente primaria"),
    session: Session = Depends(get_session),
    user_id: str = Depends(get_current_user_id),
):
    """Distribución por campos historiográficos (fondo, serie, tipo documentario, lugar)."""
    service = AnalyticsService(session)
    return service.distribucion_campo_historiografico(fuente_primaria_id)