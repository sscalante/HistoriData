#!/usr/bin/env python3
"""
Genera el SQL completo para Supabase desde el archivo de migración Alembic.
Incluye ENUMs, Tablas, Índices y Foreign Keys.
"""
import re
from pathlib import Path

MIGRATION_FILE = Path(__file__).parent / "alembic" / "versions" / "001_initial_schema_supabase.py"
OUTPUT_FILE = Path(__file__).parent / "migracion_supabase_completa.sql"

def extract_full_sql():
    """Extrae todo el SQL del archivo de migración."""
    with open(MIGRATION_FILE, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Extraer la función upgrade() completa
    upgrade_match = re.search(r'def upgrade\(\) -> None:(.*?)(?=\ndef downgrade|\Z)', content, re.DOTALL)
    if not upgrade_match:
        raise ValueError("No se encontró la función upgrade()")
    
    upgrade_content = upgrade_match.group(1)
    
    # Encontrar todas las llamadas a op.execute, op.create_table, op.create_index, op.create_foreign_key
    # Usar un enfoque más robusto: evaluar el código Python en un entorno controlado
    
    # Preparar un namespace para ejecutar el código
    namespace = {
        'op': OpMock(),
        'sa': sa,
        'postgresql': postgresql,
    }
    
    # Ejecutar el código de upgrade en el mock
    exec(upgrade_content, namespace)
    
    return namespace['op'].get_sql()

class OpMock:
    def __init__(self):
        self.statements = []
    
    def execute(self, sql):
        self.statements.append(sql.strip() + ';')
    
    def create_table(self, name, *columns, **kwargs):
        cols = []
        constraints = []
        for col in columns:
            if hasattr(col, 'compile'):
                # Es un objeto Column de SQLAlchemy
                cols.append(str(col.compile(dialect=postgresql.dialect())))
            else:
                cols.append(str(col))
        
        sql = f'CREATE TABLE {name} (\n    ' + ',\n    '.join(cols) + '\n);'
        self.statements.append(sql)
    
    def create_index(self, name, table, columns, **kwargs):
        cols = ', '.join(columns)
        self.statements.append(f'CREATE INDEX {name} ON {table} ({cols});')
    
    def create_foreign_key(self, name, source, target, local_cols, remote_cols, **kwargs):
        local = ', '.join(local_cols)
        remote = ', '.join(remote_cols)
        self.statements.append(
            f'ALTER TABLE {source} ADD CONSTRAINT {name} '
            f'FOREIGN KEY ({local}) REFERENCES {target} ({remote});'
        )
    
    def get_sql(self):
        return '\n\n'.join(self.statements)

# Importar SQLAlchemy
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
from typing import Sequence, Union

# Leer el archivo
with open(MIGRATION_FILE, 'r', encoding='utf-8') as f:
    content = f.read()

# Extraer la función upgrade
upgrade_match = re.search(r'def upgrade\(\) -> None:(.*?)(?=\ndef downgrade|\Z)', content, re.DOTALL)
if upgrade_match:
    upgrade_code = upgrade_match.group(1)
else:
    raise ValueError("No se encontró upgrade()")

# Crear mock de op
op = OpMock()

# Ejecutar el código en un namespace controlado
exec_globals = {
    'op': op,
    'sa': sa,
    'postgresql': postgresql,
    'Sequence': Sequence,
    'Union': Union,
}

# Corregir indentación del código extraído
upgrade_code = upgrade_code.strip()
if upgrade_code:
    lines = upgrade_code.split('\n')
    if lines:
        min_indent = min(len(line) - len(line.lstrip()) for line in lines if line.strip())
        upgrade_code = '\n'.join(line[min_indent:] if line.strip() else '' for line in lines)

try:
    exec(upgrade_code, exec_globals)
    print(f"Statements generados: {len(op.statements)}")
    
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        f.write("-- Migración completa para Supabase/PostgreSQL\n")
        f.write("-- Generada desde 001_initial_schema_supabase.py\n\n")
        for stmt in op.statements:
            f.write(stmt + '\n\n')
    
    print(f"SQL guardado en: {OUTPUT_FILE}")
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()