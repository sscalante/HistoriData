from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class FechaBase(BaseModel):
    texto: str
    fecha_inicio: Optional[str] = None
    fecha_fin: Optional[str] = None
    tipo: Optional[str] = None
    contexto: Optional[str] = None
    metadata_json: Optional[str] = None


class FechaCreate(FechaBase):
    pass


class FechaResponse(FechaBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
