from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class AutorBase(BaseModel):
    nombre: str
    apellido: Optional[str] = None
    seudonimo: Optional[str] = None
    fecha_nacimiento: Optional[str] = None
    fecha_muerte: Optional[str] = None
    nacionalidad: Optional[str] = None
    biografia: Optional[str] = None
    metadata_json: Optional[str] = None


class AutorCreate(AutorBase):
    pass


class AutorResponse(AutorBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
