from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime

from app.db.session import Base


class Nota(Base):
    __tablename__ = "notas"

    id = Column(Integer, primary_key=True, index=True)
    fuente_id = Column(Integer, ForeignKey("fuentes.id"))
    tipo = Column(String(50))
    numero = Column(Integer)
    texto = Column(Text, nullable=False)
    id_xml = Column(String(50))
    created_at = Column(DateTime, default=datetime.utcnow)

    fuente = relationship("Fuente", back_populates="notas_documento")
