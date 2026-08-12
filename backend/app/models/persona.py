from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime

from app.db.session import Base


class Persona(Base):
    __tablename__ = "personas"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(255), nullable=False)
    apellido = Column(String(255))
    alias = Column(String(255))
    fecha_nacimiento = Column(String(50))
    fecha_muerte = Column(String(50))
    nacionalidad = Column(String(100))
    biografia = Column(Text)
    metadata_json = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    eventos = relationship("Evento", secondary="evento_persona", back_populates="personas")
    fuentes = relationship("Fuente", secondary="fuente_persona", back_populates="personas")
