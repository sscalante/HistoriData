from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class NotaBase(BaseModel):
    fuente_id: Optional[int] = None
    tipo: Optional[str] = None
    numero: Optional[int] = None
    texto: str
    id_xml: Optional[str] = None


class NotaCreate(NotaBase):
    pass


class NotaResponse(NotaBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True
