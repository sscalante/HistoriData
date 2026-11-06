from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey, func
from sqlalchemy.orm import relationship

from app.db.session import Base


class Documento(Base):
    __tablename__ = "documentos"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String(36), nullable=True, index=True)  # UUID from Supabase Auth
    nombre = Column(String(255), nullable=False)
    ruta_archivo = Column(String(500), nullable=True)
    contenido_texto = Column(Text, default="")
    contenido_markdown = Column(Text, nullable=True)
    tablas_json = Column(Text, nullable=True)
    procesado = Column(Boolean, default=False)
    fecha_procesamiento = Column(DateTime, nullable=True)
    proyecto_id = Column(Integer, ForeignKey("proyectos.id"), nullable=True)
    fuente_id = Column(Integer, ForeignKey("fuentes.id"), nullable=True)
    fuente_primaria_id = Column(Integer, ForeignKey("fuentes_primarias.id"), nullable=True)

    # --- Ficha técnica (se rellena automáticamente al procesar) ---
    hash_sha256 = Column(String(64), nullable=True, index=True)
    tamano_bytes = Column(Integer, nullable=True)
    formato = Column(String(20), nullable=True)
    paginas = Column(Integer, nullable=True)
    requiere_ocr = Column(Boolean, default=False)
    ocr_aplicado = Column(Boolean, default=False)
    metodo_extraccion = Column(String(50), nullable=True)
    confianza_extraccion = Column(String(50), nullable=True)
    tiempo_procesamiento_ms = Column(Integer, nullable=True)
    num_entidades = Column(Integer, nullable=True)

    # --- Ficha histórica/archivística (metadata real del documento) ---
    signatura = Column(String(100), nullable=True)
    fondo = Column(String(200), nullable=True)
    coleccion = Column(String(200), nullable=True)
    serie = Column(String(200), nullable=True)
    legajo = Column(String(100), nullable=True)
    expediente = Column(String(100), nullable=True)
    folio_inicio = Column(String(50), nullable=True)
    folio_fin = Column(String(50), nullable=True)
    repositorio = Column(String(255), nullable=True)
    fecha_documento = Column(String(100), nullable=True)
    lugar_expedicion = Column(String(255), nullable=True)
    tipo_documental = Column(String(100), nullable=True)
    idioma = Column(String(50), nullable=True)
    soporte = Column(String(100), nullable=True)

    creado = Column(DateTime, server_default=func.now())

    proyecto = relationship("Proyecto", back_populates="documentos")
    fuente_primaria = relationship("FuentePrimaria", back_populates="documentos", foreign_keys="Documento.fuente_primaria_id")