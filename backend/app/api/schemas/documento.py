from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class DocumentoBase(BaseModel):
    nombre: str
    ruta_archivo: Optional[str] = None
    contenido_texto: Optional[str] = ""
    procesado: Optional[bool] = False
    proyecto_id: Optional[int] = None
    fuente_id: Optional[int] = None
    # Ficha histórica/archivística
    signatura: Optional[str] = None
    fondo: Optional[str] = None
    coleccion: Optional[str] = None
    serie: Optional[str] = None
    legajo: Optional[str] = None
    expediente: Optional[str] = None
    folio_inicio: Optional[str] = None
    folio_fin: Optional[str] = None
    repositorio: Optional[str] = None
    fecha_documento: Optional[str] = None
    lugar_expedicion: Optional[str] = None
    tipo_documental: Optional[str] = None
    idioma: Optional[str] = None
    soporte: Optional[str] = None


class DocumentoCreate(DocumentoBase):
    pass


class DocumentoResponse(DocumentoBase):
    id: int
    creado: datetime
    # Ficha técnica (solo lectura, se rellena al procesar)
    hash_sha256: Optional[str] = None
    tamano_bytes: Optional[int] = None
    formato: Optional[str] = None
    paginas: Optional[int] = None
    requiere_ocr: Optional[bool] = False
    ocr_aplicado: Optional[bool] = False
    metodo_extraccion: Optional[str] = None
    confianza_extraccion: Optional[str] = None
    tiempo_procesamiento_ms: Optional[int] = None
    num_entidades: Optional[int] = None
    fecha_procesamiento: Optional[datetime] = None
    tablas_json: Optional[str] = None

    class Config:
        from_attributes = True
