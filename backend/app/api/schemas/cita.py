from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class CitaBase(BaseModel):
    texto: str
    fuente_id: Optional[int] = None
    pagina: Optional[str] = None
    contexto: Optional[str] = None
    metadata_json: Optional[str] = None


class CitaCreate(CitaBase):
    pass


class CitaResponse(CitaBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
