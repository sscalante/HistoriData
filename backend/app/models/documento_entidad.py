from sqlalchemy import Column, Integer, String, Float, Text, DateTime, ForeignKey, Index
from app.db.session import Base


class DocumentoEntidadValidada(Base):
    """Modelo de asociación para entidades validadas por documento con metadatos de extracción y validación."""
    __tablename__ = "documento_entidad_validada"
    
    id = Column(Integer, primary_key=True, index=True)
    documento_id = Column(Integer, ForeignKey("documentos.id"), nullable=False, index=True)
    entidad_extraida_id = Column(Integer, ForeignKey("entidades_extraidas.id"), nullable=False, index=True)
    
    # Metadatos de extracción
    posicion_texto = Column(Integer, nullable=True)  # Posición en el texto
    grado_confianza = Column(Float, nullable=False, default=1.0)  # Confianza final tras validación
    estrategias_validacion = Column(Text, nullable=True)  # Estrategias aplicadas
    
    # Metadatos de validación/curación
    validada_por = Column(String(100), nullable=True)  # Usuario o sistema que validó
    fecha_validacion = Column(DateTime, nullable=True)
    notas_validacion = Column(Text, nullable=True)
    
    # Sin relación ORM directa con Documento para evitar problemas de registro
    # Se accede a través de session.query(DocumentoEntidadValidada).filter(documento_id=...)
    
    # Índices compuestos
    __table_args__ = (
        Index('ix_documento_entidad_doc', documento_id),
        Index('ix_documento_entidad_entidad', entidad_extraida_id),
        Index('ix_documento_entidad_confianza', documento_id, grado_confianza.desc()),
    )