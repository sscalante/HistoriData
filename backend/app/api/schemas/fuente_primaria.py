from pydantic import BaseModel, field_validator
from typing import Optional, List, Any
from datetime import datetime
import json


class FechaDetalleBase(BaseModel):
    expresion_original: Optional[str] = None
    anio_inicio: Optional[int] = None
    mes_inicio: Optional[int] = None
    dia_inicio: Optional[int] = None
    anio_fin: Optional[int] = None
    mes_fin: Optional[int] = None
    dia_fin: Optional[int] = None
    precision: Optional[str] = None
    tipo_fecha: Optional[str] = None
    origen: Optional[str] = None
    nota_justificativa: Optional[str] = None


class ParticipanteBase(BaseModel):
    entidad_id: int
    entidad_tipo: str
    rol: str
    confirmacion: Optional[str] = "sin_completar"
    nota_justificativa: Optional[str] = None


class FragmentoBase(BaseModel):
    texto: str
    tipo: str = "cita_textual"
    localizacion: Optional[str] = None
    temas: List[str] = []
    nota_investigador: Optional[str] = None
    adjunto_id: Optional[int] = None

    @field_validator("temas", mode="before")
    @classmethod
    def _parse_temas(cls, v):
        if isinstance(v, str):
            try:
                return json.loads(v)
            except json.JSONDecodeError:
                return []
        return v or []


class FragmentoCreate(FragmentoBase):
    pass


class FragmentoResponse(FragmentoBase):
    id: int
    fuente_primaria_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class AdjuntoBase(BaseModel):
    documento_id: int
    descripcion: Optional[str] = None
    autoria_credito: Optional[str] = None
    condiciones_uso: Optional[str] = None
    restricciones_acceso: Optional[str] = None


class AdjuntoCreate(AdjuntoBase):
    pass


class AdjuntoResponse(AdjuntoBase):
    id: int
    nombre_archivo: str
    formato: Optional[str] = None
    tamano_bytes: Optional[int] = None
    preview_url: Optional[str] = None


class RelacionFuenteBase(BaseModel):
    fuente_destino_id: int
    tipo_relacion: str
    nota: Optional[str] = None


class RelacionFuenteCreate(RelacionFuenteBase):
    pass


class RelacionFuenteResponse(RelacionFuenteBase):
    fuente_origen_id: int
    fuente_destino_codigo: Optional[str] = None
    fuente_destino_titulo: Optional[str] = None


class FuentePrimariaBase(BaseModel):
    tipo_fuente: str
    nivel_registro: str = "documento_individual"
    titulo_original: Optional[str] = None
    titulo_investigador: Optional[str] = None
    descripcion_breve: Optional[str] = None
    idiomas: List[str] = []
    estado_registro: str = "borrador"

    archivo_repositorio: Optional[str] = None
    fondo: Optional[str] = None
    seccion: Optional[str] = None
    serie: Optional[str] = None
    caja: Optional[str] = None
    expediente: Optional[str] = None
    signatura: Optional[str] = None
    folios: Optional[str] = None
    url_consulta: Optional[str] = None
    fecha_consulta: Optional[str] = None
    autor_entidad_productora: Optional[str] = None
    destinatarios: Optional[str] = None
    fecha_produccion: Optional[str] = None
    lugar_produccion: Optional[str] = None
    soporte: Optional[str] = None
    extension: Optional[str] = None
    original_o_copia: Optional[str] = None
    estado_conservacion: Optional[str] = None
    legibilidad: Optional[str] = None

    resumen: Optional[str] = None
    transcripcion: Optional[str] = None
    version_modernizada: Optional[str] = None
    fragmentos_destacados: List[str] = []

    preguntas_investigacion: Optional[str] = None
    observaciones_criticas: Optional[str] = None
    interpretacion_investigador: Optional[str] = None
    limitaciones_fuente: Optional[str] = None
    relaciones_otras_fuentes: Optional[str] = None

    adjuntos: List[AdjuntoCreate] = []
    fecha_produccion_detalle: Optional[FechaDetalleBase] = None
    participantes: List[ParticipanteBase] = []
    fragmentos: List[FragmentoCreate] = []
    relaciones: List[RelacionFuenteCreate] = []

    @field_validator('idiomas', 'fragmentos_destacados', 'participantes', 'fragmentos', 'relaciones', 'adjuntos', mode='before')
    @classmethod
    def parse_json_if_string(cls, v):
        if isinstance(v, str):
            try:
                return json.loads(v)
            except json.JSONDecodeError:
                return []
        return v or []

    @field_validator('fecha_produccion_detalle', mode='before')
    @classmethod
    def parse_fecha_detalle(cls, v):
        if isinstance(v, str):
            try:
                return json.loads(v)
            except json.JSONDecodeError:
                return None
        return v


class FuentePrimariaCreate(FuentePrimariaBase):
    pass


class FuentePrimariaUpdate(FuentePrimariaBase):
    pass


class FuentePrimariaResponse(FuentePrimariaBase):
    id: int
    codigo_interno: str
    created_at: datetime
    updated_at: datetime
    participantes: List[ParticipanteBase] = []
    fragmentos: List[FragmentoResponse] = []
    relaciones: List[RelacionFuenteResponse] = []
    adjuntos: List[AdjuntoResponse] = []

    class Config:
        from_attributes = True


class FuentePrimariaListResponse(BaseModel):
    id: int
    codigo_interno: str
    tipo_fuente: str
    titulo_original: Optional[str] = None
    titulo_investigador: Optional[str] = None
    estado_registro: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True