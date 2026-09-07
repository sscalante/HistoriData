from sqlalchemy import Column, Integer, String, Float, Text, DateTime, ForeignKey, func
from app.db.session import Base


class EntidadExtraida(Base):
    __tablename__ = "entidades_extraidas"

    id = Column(Integer, primary_key=True, index=True)
    documento_id = Column(Integer, ForeignKey("documentos.id"), nullable=True)
    tipo = Column(String(50), nullable=False, index=True)
    texto = Column(String(500), nullable=False)
    confianza = Column(Float, default=0.0)
    contexto = Column(Text, nullable=True)
    normalizado = Column(String(500), nullable=True)
    frecuencia = Column(Integer, default=1)
    estrategias = Column(Text, nullable=True)
    metadata_json = Column(Text, nullable=True)
    # Segmento del documento donde aparece (folio/sección/%-posición)
    segmento = Column(String(255), nullable=True)
    # Trazabilidad hacia catálogo curado tras promoción
    entidad_curada_tipo = Column(String(50), nullable=True)
    entidad_curada_id = Column(Integer, nullable=True)
    creado = Column(DateTime, server_default=func.now())
