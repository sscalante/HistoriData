from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class EventoBase(BaseModel):
    titulo: str
    descripcion: Optional[str] = None
    fecha_inicio: Optional[str] = None
    fecha_fin: Optional[str] = None
    tipo: Optional[str] = None
    metadata_json: Optional[str] = None


class EventoCreate(EventoBase):
    pass


class EventoResponse(EventoBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
