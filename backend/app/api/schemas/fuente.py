from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class FuenteBase(BaseModel):
    titulo: str
    subtitulo: Optional[str] = None
    autor: Optional[str] = None
    tipo: Optional[str] = None
    fecha: Optional[str] = None
    periodo: Optional[str] = None
    idioma: Optional[str] = None
    editorial: Optional[str] = None
    volumen: Optional[str] = None
    paginas: Optional[str] = None
    resumen: Optional[str] = None
    contenido: Optional[str] = None
    observaciones: Optional[str] = None
    notas: Optional[str] = None
    archivo: Optional[str] = None
    metadata_json: Optional[str] = None


class FuenteCreate(FuenteBase):
    pass


class FuenteResponse(FuenteBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
