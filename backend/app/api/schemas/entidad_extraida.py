from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class EntidadExtraidaResponse(BaseModel):
    id: int
    documento_id: Optional[int] = None
    tipo: str
    texto: str
    confianza: float
    frecuencia: Optional[int] = 1
    contexto: Optional[str] = None
    normalizado: Optional[str] = None
    estrategias: Optional[str] = None
    creado: Optional[datetime] = None
    documento_nombre: Optional[str] = None

    model_config = {"from_attributes": True}
