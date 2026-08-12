from sqlalchemy import Column, Integer, String, Float, Text, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime

from app.db.session import Base


class Lugar(Base):
    __tablename__ = "lugares"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(255), nullable=False)
    tipo = Column(String(100))
    latitud = Column(Float)
    longitud = Column(Float)
    pais = Column(String(100))
    region = Column(String(100))
    metadata_json = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    eventos = relationship("Evento", secondary="evento_lugar", back_populates="lugares")
    fuentes = relationship("Fuente", secondary="fuente_lugar", back_populates="lugares")
