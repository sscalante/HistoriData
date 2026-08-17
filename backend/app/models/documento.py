from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey, func
from sqlalchemy.orm import relationship

from app.db.session import Base


class Documento(Base):
    __tablename__ = "documentos"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(255), nullable=False)
    ruta_archivo = Column(String(500), nullable=True)
    contenido_texto = Column(Text, default="")
    procesado = Column(Boolean, default=False)
    fecha_procesamiento = Column(DateTime, nullable=True)
    proyecto_id = Column(Integer, ForeignKey("proyectos.id"), nullable=True)
    creado = Column(DateTime, server_default=func.now())

    proyecto = relationship("Proyecto", back_populates="documentos")
