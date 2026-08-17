from sqlalchemy import Column, Integer, String, Text, DateTime
from datetime import datetime

from app.db.session import Base


class Cargo(Base):
    __tablename__ = "cargos"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(255), nullable=False, unique=True)
    descripcion = Column(Text)
    tipo = Column(String(100))
    periodo = Column(String(100))
    metadata_json = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
