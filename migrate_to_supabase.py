#!/usr/bin/env python3
"""
Script para migrar datos de SQLite local a Supabase (PostgreSQL).
Ejecutar después de crear las tablas en Supabase con la migración Alembic.
"""

import os
import sys
import json
import sqlite3
from pathlib import Path

# Añadir backend al path
sys.path.insert(0, str(Path(__file__).parent / "backend"))

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from app.config import DATABASE_URL

# Configuración
SQLITE_DB = Path(__file__).parent / "backend" / "database" / "historiografia.db"
SUPABASE_DB_URL = DATABASE_URL

def get_sqlite_tables():
    """Obtener lista de tablas en SQLite."""
    conn = sqlite3.connect(SQLITE_DB)
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' AND name NOT LIKE 'alembic_%'")
    tables = [row[0] for row in cursor.fetchall()]
    conn.close()
    return tables

def get_table_data(table_name):
    """Obtener todos los datos de una tabla SQLite."""
    conn = sqlite3.connect(SQLITE_DB)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute(f"SELECT * FROM {table_name}")
    rows = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return rows

def migrate_table(pg_engine, table_name, data):
    """Migrar datos a PostgreSQL."""
    if not data:
        print(f"  {table_name}: 0 registros (vacío)")
        return
    
    columns = list(data[0].keys())
    placeholders = ', '.join([f':{col}' for col in columns])
    cols = ', '.join([f'"{col}"' for col in columns])
    
    # Para tablas con id serial, omitir el id si es autoincremental
    # Pero en nuestro caso, los IDs vienen de SQLite y queremos preservarlos
    insert_sql = f'INSERT INTO "{table_name}" ({cols}) VALUES ({placeholders}) ON CONFLICT (id) DO NOTHING'
    
    with pg_engine.connect() as conn:
        try:
            conn.execute(text(insert_sql), data)
            conn.commit()
            print(f"  {table_name}: {len(data)} registros migrados")
        except Exception as e:
            print(f"  {table_name}: ERROR - {e}")
            conn.rollback()

def main():
    print(f"Migrando desde: {SQLITE_DB}")
    print(f"Hacia: {SUPABASE_DB_URL}")
    print()
    
    # Verificar que existe la BD SQLite
    if not SQLITE_DB.exists():
        print(f"ERROR: No se encuentra {SQLITE_DB}")
        return
    
    # Conectar a PostgreSQL (Supabase)
    pg_engine = create_engine(SUPABASE_DB_URL)
    
    # Obtener tablas
    tables = get_sqlite_tables()
    print(f"Tablas a migrar: {len(tables)}")
    print()
    
    # Orden de migración (respetando FKs)
    ordered_tables = [
        'personas', 'lugares', 'instituciones', 'conceptos', 'eventos',
        'cargos', 'fechas', 'autores', 'etiquetas', 'proyectos',
        'fuentes', 'documentos', 'entidades_extraidas',
        'fuente_persona', 'fuente_lugar', 'fuente_institucion', 
        'fuente_concepto', 'fuente_etiqueta', 'fuente_autor',
        'evento_fuente', 'evento_lugar', 'evento_persona',
        'relaciones', 'notas', 'citas',
        # Tablas nuevas de fuentes_primarias
        'fuentes_primarias', 'fragmentos_fuente',
        'fuente_primaria_persona', 'fuente_primaria_lugar',
        'fuente_primaria_institucion', 'fuente_primaria_concepto',
        'fuente_primaria_relacion',
    ]
    
    # Filtrar solo tablas que existen
    existing_tables = [t for t in ordered_tables if t in tables]
    
    for table in existing_tables:
        data = get_table_data(table)
        migrate_table(pg_engine, table, data)
    
    # Migrar tablas restantes no listadas
    remaining = [t for t in tables if t not in ordered_tables]
    for table in remaining:
        data = get_table_data(table)
        migrate_table(pg_engine, table, data)
    
    print("\n✅ Migración completada")

if __name__ == '__main__':
    main()