from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class DocumentoBase(BaseModel):
    nombre: str
    ruta_archivo: Optional[str] = None
    contenido_texto: Optional[str] = ""
    procesado: Optional[bool] = False
    proyecto_id: Optional[int] = None


class DocumentoCreate(DocumentoBase):
    pass


class DocumentoResponse(DocumentoBase):
    id: int
    creado: datetime

    class Config:
        from_attributes = True
