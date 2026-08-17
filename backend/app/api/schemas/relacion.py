from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class RelacionBase(BaseModel):
    tipo_a: str
    id_a: int
    tipo_b: str
    id_b: int
    tipo_relacion: str = "coocurre"
    peso: int = 1


class RelacionCreate(RelacionBase):
    pass


class RelacionResponse(RelacionBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True
