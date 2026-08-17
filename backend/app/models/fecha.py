from sqlalchemy import Column, Integer, String, Text, DateTime
from datetime import datetime

from app.db.session import Base


class Fecha(Base):
    __tablename__ = "fechas"

    id = Column(Integer, primary_key=True, index=True)
    texto = Column(String(255), nullable=False)
    fecha_inicio = Column(String(50))
    fecha_fin = Column(String(50))
    tipo = Column(String(100))
    contexto = Column(Text)
    metadata_json = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
