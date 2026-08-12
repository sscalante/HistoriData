from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Table
from sqlalchemy.orm import relationship
from datetime import datetime

from app.db.session import Base


evento_fuente = Table(
    "evento_fuente", Base.metadata,
    Column("evento_id", Integer, ForeignKey("eventos.id")),
    Column("fuente_id", Integer, ForeignKey("fuentes.id")),
)

evento_persona = Table(
    "evento_persona", Base.metadata,
    Column("evento_id", Integer, ForeignKey("eventos.id")),
    Column("persona_id", Integer, ForeignKey("personas.id")),
)

evento_lugar = Table(
    "evento_lugar", Base.metadata,
    Column("evento_id", Integer, ForeignKey("eventos.id")),
    Column("lugar_id", Integer, ForeignKey("lugares.id")),
)


class Evento(Base):
    __tablename__ = "eventos"

    id = Column(Integer, primary_key=True, index=True)
    titulo = Column(String(255), nullable=False)
    descripcion = Column(Text)
    fecha_inicio = Column(String(50))
    fecha_fin = Column(String(50))
    tipo = Column(String(100))
    metadata_json = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    fuentes = relationship("Fuente", secondary=evento_fuente, back_populates="eventos")
    personas = relationship("Persona", secondary=evento_persona, back_populates="eventos")
    lugares = relationship("Lugar", secondary=evento_lugar, back_populates="eventos")
