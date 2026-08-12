from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime

from app.db.session import Base


class Concepto(Base):
    __tablename__ = "conceptos"

    id = Column(Integer, primary_key=True, index=True)
    termino = Column(String(255), nullable=False)
    definicion = Column(Text)
    ambito = Column(String(100))
    metadata_json = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    fuentes = relationship("Fuente", secondary="fuente_concepto", back_populates="conceptos")
