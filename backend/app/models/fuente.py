from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime

from app.db.session import Base


class Fuente(Base):
    __tablename__ = "fuentes"

    id = Column(Integer, primary_key=True, index=True)
    titulo = Column(String(255), nullable=False)
    subtitulo = Column(String(255))
    autor = Column(String(255))
    tipo = Column(String(100))
    fecha = Column(String(50))
    periodo = Column(String(100))
    idioma = Column(String(50))
    editorial = Column(String(255))
    volumen = Column(String(100))
    paginas = Column(String(100))
    resumen = Column(Text)
    contenido = Column(Text)
    observaciones = Column(Text)
    notas = Column(Text)
    archivo = Column(String(255))
    metadata_json = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    eventos = relationship("Evento", secondary="evento_fuente", back_populates="fuentes")
    citas = relationship("Cita", back_populates="fuente")
    personas = relationship("Persona", secondary="fuente_persona", back_populates="fuentes")
    lugares = relationship("Lugar", secondary="fuente_lugar", back_populates="fuentes")
    instituciones = relationship("Institucion", secondary="fuente_institucion", back_populates="fuentes")
    conceptos = relationship("Concepto", secondary="fuente_concepto", back_populates="fuentes")
    etiquetas = relationship("Etiqueta", secondary="fuente_etiqueta", back_populates="fuentes")
    autores = relationship("Autor", secondary="fuente_autor", back_populates="fuentes")
    notas_documento = relationship("Nota", back_populates="fuente", cascade="all, delete-orphan")
    documentos = relationship("Documento", foreign_keys="Documento.fuente_id")
