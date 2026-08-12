from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class InstitucionBase(BaseModel):
    nombre: str
    tipo: Optional[str] = None
    pais: Optional[str] = None
    fecha_fundacion: Optional[str] = None
    descripcion: Optional[str] = None
    metadata_json: Optional[str] = None


class InstitucionCreate(InstitucionBase):
    pass


class InstitucionResponse(InstitucionBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
