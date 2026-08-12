from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, func

from app.db.session import Base


class Documento(Base):
    __tablename__ = "documentos"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(255), nullable=False)
    ruta_archivo = Column(String(500), nullable=True)
    contenido_texto = Column(Text, default="")
    procesado = Column(Boolean, default=False)
    fecha_procesamiento = Column(DateTime, nullable=True)
    creado = Column(DateTime, server_default=func.now())
