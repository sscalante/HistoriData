from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, func
from sqlalchemy.orm import relationship

from app.db.session import Base


class Proyecto(Base):
    __tablename__ = "proyectos"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(200), nullable=False)
    descripcion = Column(Text, default="")
    tema = Column(String(100), default="")
    periodo = Column(String(100), default="")
    region = Column(String(100), default="")
    idiomas_fuente = Column(String(200), default="")
    notas = Column(Text, default="")
    metadata_json = Column(Text, default="{}")
    creado = Column(DateTime, server_default=func.now())
    actualizado = Column(DateTime, server_default=func.now(), onupdate=func.now())

    documentos = relationship("Documento", back_populates="proyecto")
