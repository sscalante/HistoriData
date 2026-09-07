from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class CargoBase(BaseModel):
    nombre: str
    descripcion: Optional[str] = None
    tipo: Optional[str] = None
    periodo: Optional[str] = None
    metadata_json: Optional[str] = None


class CargoCreate(CargoBase):
    pass


class CargoResponse(CargoBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
