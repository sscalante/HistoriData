from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Boolean, Enum as SQLEnum, Table
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

from app.db.session import Base


class TipoFuentePrimaria(str, enum.Enum):
    correspondencia = "correspondencia"
    documento_administrativo = "documento_administrativo"
    expediente_judicial = "expediente_judicial"
    prensa = "prensa"
    fotografia = "fotografia"
    mapa = "mapa"
    entrevista = "entrevista"
    testimonio_oral = "testimonio_oral"
    otro = "otro"


class NivelRegistro(str, enum.Enum):
    documento_individual = "documento_individual"
    conjunto_documental = "conjunto_documental"


class EstadoRegistro(str, enum.Enum):
    borrador = "borrador"
    pendiente_revision = "pendiente_revision"
    revisado = "revisado"


class TipoFragmento(str, enum.Enum):
    cita_textual = "cita_textual"
    paráfrasis = "parafrasis"


class TipoRelacionFuente(str, enum.Enum):
    forma_parte_de = "forma_parte_de"
    es_copia_de = "es_copia_de"
    responde_a = "responde_a"
    se_relaciona_con = "se_relaciona_con"


class TipoFecha(str, enum.Enum):
    exacta = "exacta"
    aproximada = "aproximada"
    incierta = "incierta"


class OrigenFecha(str, enum.Enum):
    explicito = "explicito"
    inferido = "inferido"


class PrecisionFecha(str, enum.Enum):
    dia = "dia"
    mes = "mes"
    anio = "anio"
    intervalo = "intervalo"
    desconocida = "desconocida"


class TipoParticipacion(str, enum.Enum):
    autor = "autor"
    remitente = "remitente"
    destinatario = "destinatario"
    persona_mencionada = "persona_mencionada"
    entidad_productora = "entidad_productora"
    entrevistador = "entrevistador"
    entrevistado = "entrevistado"
    fotografo = "fotografo"
    persona_representada = "persona_representada"
    otro = "otro"


class EstadoConservacion(str, enum.Enum):
    bueno = "bueno"
    regular = "regular"
    malo = "malo"
    desconocido = "desconocido"
    no_aplica = "no_aplica"


class NivelDesconocido(str, enum.Enum):
    sin_completar = "sin_completar"
    desconocido = "desconocido"
    no_aplica = "no_aplica"


fuente_primaria_persona = Table(
    "fuente_primaria_persona", Base.metadata,
    Column("fuente_primaria_id", Integer, ForeignKey("fuentes_primarias.id")),
    Column("persona_id", Integer, ForeignKey("personas.id")),
    Column("rol", SQLEnum(TipoParticipacion), nullable=False),
    Column("confirmacion", SQLEnum(NivelDesconocido), nullable=True, default=NivelDesconocido.sin_completar),
    Column("nota_justificativa", Text),
)

fuente_primaria_lugar = Table(
    "fuente_primaria_lugar", Base.metadata,
    Column("fuente_primaria_id", Integer, ForeignKey("fuentes_primarias.id")),
    Column("lugar_id", Integer, ForeignKey("lugares.id")),
    Column("rol", String(100)),
    Column("confirmacion", SQLEnum(NivelDesconocido), nullable=True, default=NivelDesconocido.sin_completar),
    Column("nota_justificativa", Text),
)

fuente_primaria_institucion = Table(
    "fuente_primaria_institucion", Base.metadata,
    Column("fuente_primaria_id", Integer, ForeignKey("fuentes_primarias.id")),
    Column("institucion_id", Integer, ForeignKey("instituciones.id")),
    Column("rol", String(100)),
    Column("confirmacion", SQLEnum(NivelDesconocido), nullable=True, default=NivelDesconocido.sin_completar),
    Column("nota_justificativa", Text),
)

fuente_primaria_concepto = Table(
    "fuente_primaria_concepto", Base.metadata,
    Column("fuente_primaria_id", Integer, ForeignKey("fuentes_primarias.id")),
    Column("concepto_id", Integer, ForeignKey("conceptos.id")),
    Column("rol", String(100)),
)

fuente_primaria_relacion = Table(
    "fuente_primaria_relacion", Base.metadata,
    Column("fuente_origen_id", Integer, ForeignKey("fuentes_primarias.id")),
    Column("fuente_destino_id", Integer, ForeignKey("fuentes_primarias.id")),
    Column("tipo_relacion", SQLEnum(TipoRelacionFuente), nullable=False),
    Column("nota", Text),
)


class FuentePrimaria(Base):
    __tablename__ = "fuentes_primarias"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String(36), nullable=True, index=True)  # UUID from Supabase Auth
    codigo_interno = Column(String(50), unique=True, nullable=False, index=True)

    # A. Identificación
    tipo_fuente = Column(SQLEnum(TipoFuentePrimaria), nullable=False)
    nivel_registro = Column(SQLEnum(NivelRegistro), nullable=False, default=NivelRegistro.documento_individual)
    titulo_original = Column(String(500))
    titulo_investigador = Column(String(500))
    descripcion_breve = Column(Text)
    idiomas = Column(Text)  # JSON array de idiomas
    estado_registro = Column(SQLEnum(EstadoRegistro), nullable=False, default=EstadoRegistro.borrador)

    # B. Localización y contexto
    archivo_repositorio = Column(String(500))
    fondo = Column(String(200))
    seccion = Column(String(200))
    serie = Column(String(200))
    caja = Column(String(100))
    expediente = Column(String(100))
    signatura = Column(String(100))
    folios = Column(String(100))
    url_consulta = Column(String(500))
    fecha_consulta = Column(String(50))
    autor_entidad_productora = Column(String(500))
    destinatarios = Column(Text)
    fecha_produccion = Column(String(100))
    lugar_produccion = Column(String(255))
    soporte = Column(String(100))
    extension = Column(String(100))
    original_o_copia = Column(String(50))
    estado_conservacion = Column(SQLEnum(EstadoConservacion), nullable=True)
    legibilidad = Column(Text)

    # C. Contenido
    resumen = Column(Text)
    transcripcion = Column(Text)
    version_modernizada = Column(Text)
    fragmentos_destacados = Column(Text)  # JSON array

    # D. Análisis
    preguntas_investigacion = Column(Text)
    observaciones_criticas = Column(Text)
    interpretacion_investigador = Column(Text)
    limitaciones_fuente = Column(Text)
    relaciones_otras_fuentes = Column(Text)

    # E. Adjuntos (JSON array con metadatos)
    adjuntos = Column(Text)

    # Fechas con incertidumbre (JSON)
    fecha_produccion_detalle = Column(Text)  # JSON con estructura completa de fecha

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relaciones
    personas = relationship("Persona", secondary=fuente_primaria_persona, backref="fuentes_primarias")
    lugares = relationship("Lugar", secondary=fuente_primaria_lugar, backref="fuentes_primarias")
    instituciones = relationship("Institucion", secondary=fuente_primaria_institucion, backref="fuentes_primarias")
    conceptos = relationship("Concepto", secondary=fuente_primaria_concepto, backref="fuentes_primarias")

    # Relaciones autorreferenciales
    fuentes_relacionadas_origen = relationship(
        "FuentePrimaria",
        secondary=fuente_primaria_relacion,
        primaryjoin=id == fuente_primaria_relacion.c.fuente_origen_id,
        secondaryjoin=id == fuente_primaria_relacion.c.fuente_destino_id,
        backref="fuentes_relacionadas_destino"
    )

    # Archivos adjuntos (relación con Documento existente)
    documentos = relationship("Documento", foreign_keys="Documento.fuente_primaria_id", back_populates="fuente_primaria")


class FragmentoFuente(Base):
    __tablename__ = "fragmentos_fuente"

    id = Column(Integer, primary_key=True, index=True)
    fuente_primaria_id = Column(Integer, ForeignKey("fuentes_primarias.id"), nullable=False, index=True)
    texto = Column(Text, nullable=False)
    tipo = Column(SQLEnum(TipoFragmento), nullable=False, default=TipoFragmento.cita_textual)
    localizacion = Column(String(200))
    temas = Column(Text)  # JSON array
    nota_investigador = Column(Text)
    adjunto_id = Column(Integer, ForeignKey("documentos.id"), nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    fuente_primaria = relationship("FuentePrimaria", backref="fragmentos")
    adjunto = relationship("Documento")