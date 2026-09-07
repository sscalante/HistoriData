from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

from app.config import DATABASE

engine = create_engine(f"sqlite:///{DATABASE}", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autoflush=False)


class Base(DeclarativeBase):
    pass


def get_session():
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


def init_db():
    import app.models  # noqa: F401
    Base.metadata.create_all(bind=engine)
    _migraciones_ligeras()


_NUEVAS_COLUMNAS = {
    "documentos": {
        "contenido_markdown": "TEXT",
        "tablas_json": "TEXT",
        "fuente_id": "INTEGER",
        "hash_sha256": "VARCHAR(64)",
        "tamano_bytes": "INTEGER",
        "formato": "VARCHAR(20)",
        "paginas": "INTEGER",
        "requiere_ocr": "BOOLEAN",
        "ocr_aplicado": "BOOLEAN",
        "metodo_extraccion": "VARCHAR(50)",
        "confianza_extraccion": "VARCHAR(50)",
        "tiempo_procesamiento_ms": "INTEGER",
        "num_entidades": "INTEGER",
        "signatura": "VARCHAR(100)",
        "fondo": "VARCHAR(200)",
        "coleccion": "VARCHAR(200)",
        "serie": "VARCHAR(200)",
        "legajo": "VARCHAR(100)",
        "expediente": "VARCHAR(100)",
        "folio_inicio": "VARCHAR(50)",
        "folio_fin": "VARCHAR(50)",
        "repositorio": "VARCHAR(255)",
        "fecha_documento": "VARCHAR(100)",
        "lugar_expedicion": "VARCHAR(255)",
        "tipo_documental": "VARCHAR(100)",
        "idioma": "VARCHAR(50)",
        "soporte": "VARCHAR(100)",
    },
    "entidades_extraidas": {
        "segmento": "VARCHAR(255)",
        "entidad_curada_tipo": "VARCHAR(50)",
        "entidad_curada_id": "INTEGER",
    },
}


def _migraciones_ligeras():
    """ALTER TABLE mínimos para columnas nuevas en BD existentes (SQLite)."""
    from sqlalchemy import inspect, text
    insp = inspect(engine)
    with engine.begin() as conn:
        for tabla, columnas in _NUEVAS_COLUMNAS.items():
            if tabla not in insp.get_table_names():
                continue
            existentes = {c["name"] for c in insp.get_columns(tabla)}
            for nombre, tipo in columnas.items():
                if nombre not in existentes:
                    conn.execute(text(f"ALTER TABLE {tabla} ADD COLUMN {nombre} {tipo}"))
