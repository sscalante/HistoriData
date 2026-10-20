from app.api.schemas.persona import PersonaCreate, PersonaResponse
from app.api.schemas.fuente import FuenteCreate, FuenteResponse
from app.api.schemas.evento import EventoCreate, EventoResponse
from app.api.schemas.lugar import LugarCreate, LugarResponse
from app.api.schemas.institucion import InstitucionCreate, InstitucionResponse
from app.api.schemas.autor import AutorCreate, AutorResponse
from app.api.schemas.cita import CitaCreate, CitaResponse
from app.api.schemas.concepto import ConceptoCreate, ConceptoResponse
from app.api.schemas.etiqueta import EtiquetaCreate, EtiquetaResponse
from app.api.schemas.relacion import RelacionCreate, RelacionResponse
from app.api.schemas.nota import NotaCreate, NotaResponse
from app.api.schemas.documento import DocumentoCreate, DocumentoResponse
from app.api.schemas.cargo import CargoCreate, CargoResponse
from app.api.schemas.fecha import FechaCreate, FechaResponse
from app.api.schemas.fuente_primaria import (
    FuentePrimariaCreate, FuentePrimariaUpdate, FuentePrimariaResponse, FuentePrimariaListResponse,
    FragmentoCreate, FragmentoResponse,
    AdjuntoCreate, AdjuntoResponse,
    RelacionFuenteCreate, RelacionFuenteResponse,
)

__all__ = [
    "PersonaCreate", "PersonaResponse",
    "FuenteCreate", "FuenteResponse",
    "EventoCreate", "EventoResponse",
    "LugarCreate", "LugarResponse",
    "InstitucionCreate", "InstitucionResponse",
    "AutorCreate", "AutorResponse",
    "CitaCreate", "CitaResponse",
    "ConceptoCreate", "ConceptoResponse",
    "EtiquetaCreate", "EtiquetaResponse",
    "RelacionCreate", "RelacionResponse",
    "NotaCreate", "NotaResponse",
    "DocumentoCreate", "DocumentoResponse",
    "CargoCreate", "CargoResponse",
    "FechaCreate", "FechaResponse",
    "FuentePrimariaCreate", "FuentePrimariaUpdate", "FuentePrimariaResponse", "FuentePrimariaListResponse",
    "FragmentoCreate", "FragmentoResponse",
    "AdjuntoCreate", "AdjuntoResponse",
    "RelacionFuenteCreate", "RelacionFuenteResponse",
]
