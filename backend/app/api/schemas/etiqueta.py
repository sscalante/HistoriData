from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class EtiquetaBase(BaseModel):
    nombre: str
    descripcion: Optional[str] = None


class EtiquetaCreate(EtiquetaBase):
    pass


class EtiquetaResponse(EtiquetaBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True
