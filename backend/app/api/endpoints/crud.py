from fastapi import APIRouter
from app.api.crud_base import CRUDBase
from app.api.schemas import (
    PersonaCreate, PersonaResponse,
    EventoCreate, EventoResponse,
    FuenteCreate, FuenteResponse,
    LugarCreate, LugarResponse,
    InstitucionCreate, InstitucionResponse,
    AutorCreate, AutorResponse,
    CitaCreate, CitaResponse,
    ConceptoCreate, ConceptoResponse,
    EtiquetaCreate, EtiquetaResponse,
    RelacionCreate, RelacionResponse,
    NotaCreate, NotaResponse,
    DocumentoCreate, DocumentoResponse,
    CargoCreate, CargoResponse,
    FechaCreate, FechaResponse,
)
import app.models as models

router = APIRouter(prefix="/api")

cruds = [
    (models.Persona, PersonaCreate, PersonaResponse, "personas"),
    (models.Evento, EventoCreate, EventoResponse, "eventos"),
    (models.Fuente, FuenteCreate, FuenteResponse, "fuentes"),
    (models.Lugar, LugarCreate, LugarResponse, "lugares"),
    (models.Institucion, InstitucionCreate, InstitucionResponse, "instituciones"),
    (models.Autor, AutorCreate, AutorResponse, "autores"),
    (models.Cita, CitaCreate, CitaResponse, "citas"),
    (models.Concepto, ConceptoCreate, ConceptoResponse, "conceptos"),
    (models.Etiqueta, EtiquetaCreate, EtiquetaResponse, "etiquetas"),
    (models.Relacion, RelacionCreate, RelacionResponse, "relaciones"),
    (models.Nota, NotaCreate, NotaResponse, "notas"),
    (models.Documento, DocumentoCreate, DocumentoResponse, "documentos"),
    (models.Cargo, CargoCreate, CargoResponse, "cargos"),
    (models.Fecha, FechaCreate, FechaResponse, "fechas"),
]

for model, create_schema, response_schema, prefix in cruds:
    crud = CRUDBase(model, create_schema, response_schema, prefix)
    crud.register_routes(router)
