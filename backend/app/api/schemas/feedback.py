from pydantic import BaseModel
from typing import Optional, Literal


class FeedbackSpan(BaseModel):
    texto: str
    tipo: str
    confianza: Optional[float] = None
    contexto: Optional[str] = None


class FeedbackCreate(BaseModel):
    texto: str
    accion: Literal["confirmar", "corregir", "eliminar", "agregar"]
    entity: Optional[FeedbackSpan] = None
    documento_id: Optional[int] = None
