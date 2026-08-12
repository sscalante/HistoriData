from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class LugarBase(BaseModel):
    nombre: str
    tipo: Optional[str] = None
    latitud: Optional[float] = None
    longitud: Optional[float] = None
    pais: Optional[str] = None
    region: Optional[str] = None
    metadata_json: Optional[str] = None


class LugarCreate(LugarBase):
    pass


class LugarResponse(LugarBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
