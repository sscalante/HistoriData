from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime

from app.db.session import Base


class Etiqueta(Base):
    __tablename__ = "etiquetas"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), nullable=False, unique=True)
    descripcion = Column(String(255))
    created_at = Column(DateTime, default=datetime.utcnow)

    fuentes = relationship("Fuente", secondary="fuente_etiqueta", back_populates="etiquetas")
