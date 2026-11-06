#!/usr/bin/env python3
"""
Extrae el SQL puro del archivo de migración Alembic para ejecutar directamente en Supabase.
"""
import re
import ast
from pathlib import Path

MIGRATION_FILE = Path(__file__).parent / "alembic" / "versions" / "001_initial_schema_supabase.py"
OUTPUT_FILE = Path(__file__).parent / "migracion_supabase_pura.sql"

def extract_sql_from_migration():
    """Extrae el SQL puro del archivo de migración."""
    with open(MIGRATION_FILE, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Parsear el AST para encontrar todas las llamadas a op.execute() y op.create_table()
    tree = ast.parse(content)
    
    sql_statements = []
    
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            # Buscar op.execute("SQL")
            if (isinstance(node.func, ast.Attribute) and 
                node.func.attr == 'execute' and
                isinstance(node.func.value, ast.Name) and 
                node.func.value.id == 'op'):
                if node.args and isinstance(node.args[0], ast.Constant):
                    sql = node.args[0].value
                    sql_statements.append(sql.strip())
            
            # Buscar op.create_table(...)
            elif (isinstance(node.func, ast.Attribute) and 
                  node.func.attr == 'create_table' and
                  isinstance(node.func.value, ast.Name) and 
                  node.func.value.id == 'op'):
                # Generar SQL CREATE TABLE desde los argumentos
                table_name = node.args[0].value if node.args and isinstance(node.args[0], ast.Constant) else "unknown"
                columns = []
                constraints = []
                
                for kw in node.keywords:
                    if kw.arg == 'sa.Column':
                        # Procesar columnas... esto es complejo, mejor extraer el SQL directo
                        pass
    
    # Enfoque más simple: usar regex para extraer op.execute y generar CREATE TABLE manualmente
    # Dado que el archivo ya tiene el SQL en op.execute, extraer esos
    
    # Buscar todos los op.execute("...")
    execute_pattern = r'op\.execute\("""(.*?)""")'
    executes = re.findall(execute_pattern, content, re.DOTALL)
    for sql in executes:
        sql_statements.append(sql.strip() + ';')
    
    # También buscar op.execute("...") con comillas simples
    execute_single = r"op\.execute\('''(.*?)''')"
    executes_single = re.findall(execute_single, content, re.DOTALL)
    for sql in executes_single:
        sql_statements.append(sql.strip() + ';')
    
    return sql_statements

def extract_create_tables():
    """Extrae las definiciones de tablas y genera CREATE TABLE SQL."""
    with open(MIGRATION_FILE, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Buscar op.create_table(...) y convertir a SQL
    # Esto es complejo, mejor generar el SQL manualmente basado en el modelo
    pass

if __name__ == '__main__':
    print("Extrayendo SQL del archivo de migración...")
    
    # Leer el archivo completo
    with open(MIGRATION_FILE, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Extraer todos los op.execute con SQL puro
    # Patrón para op.execute("""...""")
    pattern = r'op\.execute\("""(.*?)"""\s*\)'
    matches = re.findall(pattern, content, re.DOTALL)
    
    sql_lines = []
    for match in matches:
        sql = match.strip()
        if sql and not sql.startswith('--'):
            sql_lines.append(sql + ';')
    
    # También buscar op.execute('''...''')
    pattern2 = r"op\.execute\('''(.*?)'''\s*\)"
    matches2 = re.findall(pattern2, content, re.DOTALL)
    for match in matches2:
        sql = match.strip()
        if sql and not sql.startswith('--'):
            sql_lines.append(sql + ';')
    
    # Escribir archivo SQL
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        f.write("-- Migración inicial para Supabase/PostgreSQL\n")
        f.write("-- Generada automáticamente desde 001_initial_schema_supabase.py\n\n")
        
        for sql in sql_lines:
            f.write(sql + '\n\n')
        
        f.write("-- Tablas principales (generar desde modelos SQLAlchemy)\n")
        f.write("-- Ver archivo 001_initial_schema_supabase.py para definiciones completas\n")
    
    print(f"SQL extraído a: {OUTPUT_FILE}")
    print(f"Total statements: {len(sql_lines)}")