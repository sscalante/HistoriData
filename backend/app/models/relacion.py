from sqlalchemy import Column, Integer, String, DateTime
from datetime import datetime

from app.db.session import Base


class Relacion(Base):
    __tablename__ = "relaciones"

    id = Column(Integer, primary_key=True, index=True)
    tipo_a = Column(String(50), nullable=False)
    id_a = Column(Integer, nullable=False)
    tipo_b = Column(String(50), nullable=False)
    id_b = Column(Integer, nullable=False)
    tipo_relacion = Column(String(100), default="coocurre")
    peso = Column(Integer, default=1)
    created_at = Column(DateTime, default=datetime.utcnow)
