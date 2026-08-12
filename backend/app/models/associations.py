from sqlalchemy import Column, Integer, ForeignKey, Table

from app.db.session import Base


fuente_persona = Table(
    "fuente_persona", Base.metadata,
    Column("fuente_id", Integer, ForeignKey("fuentes.id")),
    Column("persona_id", Integer, ForeignKey("personas.id")),
)

fuente_lugar = Table(
    "fuente_lugar", Base.metadata,
    Column("fuente_id", Integer, ForeignKey("fuentes.id")),
    Column("lugar_id", Integer, ForeignKey("lugares.id")),
)

fuente_institucion = Table(
    "fuente_institucion", Base.metadata,
    Column("fuente_id", Integer, ForeignKey("fuentes.id")),
    Column("institucion_id", Integer, ForeignKey("instituciones.id")),
)

fuente_concepto = Table(
    "fuente_concepto", Base.metadata,
    Column("fuente_id", Integer, ForeignKey("fuentes.id")),
    Column("concepto_id", Integer, ForeignKey("conceptos.id")),
)

fuente_etiqueta = Table(
    "fuente_etiqueta", Base.metadata,
    Column("fuente_id", Integer, ForeignKey("fuentes.id")),
    Column("etiqueta_id", Integer, ForeignKey("etiquetas.id")),
)

fuente_autor = Table(
    "fuente_autor", Base.metadata,
    Column("fuente_id", Integer, ForeignKey("fuentes.id")),
    Column("autor_id", Integer, ForeignKey("autores.id")),
)
