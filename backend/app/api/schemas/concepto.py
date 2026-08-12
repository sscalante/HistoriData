from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class ConceptoBase(BaseModel):
    termino: str
    definicion: Optional[str] = None
    ambito: Optional[str] = None
    metadata_json: Optional[str] = None


class ConceptoCreate(ConceptoBase):
    pass


class ConceptoResponse(ConceptoBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
