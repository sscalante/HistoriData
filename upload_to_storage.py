#!/usr/bin/env python3
"""
Script para subir archivos locales a Supabase Storage.
Ejecutar después de migrar la base de datos.
"""

import os
import sys
import asyncio
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "backend"))

from supabase import create_client
from app.config import SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY, STORAGE_BUCKET_FUENTES

# Configuración
UPLOAD_DIR = Path(__file__).parent / "backend" / "data" / "uploads"
SUPABASE_URL = SUPABASE_URL
SUPABASE_KEY = SUPABASE_SERVICE_ROLE_KEY
BUCKET = STORAGE_BUCKET_FUENTES

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

async def upload_file(file_path: Path, storage_path: str):
    """Subir un archivo a Supabase Storage."""
    try:
        with open(file_path, 'rb') as f:
            content = f.read()
        
        result = supabase.storage.from_(BUCKET).upload(
            path=storage_path,
            file=content,
            file_options={"content-type": "application/octet-stream"}
        )
        
        if hasattr(result, 'error') and result.error:
            print(f"  ❌ Error subiendo {storage_path}: {result.error}")
            return False
        else:
            print(f"  ✅ Subido: {storage_path}")
            return True
    except Exception as e:
        print(f"  ❌ Error subiendo {storage_path}: {e}")
        return False

async def main():
    if not UPLOAD_DIR.exists():
        print(f"Directorio no encontrado: {UPLOAD_DIR}")
        return
    
    print(f"Subiendo archivos desde: {UPLOAD_DIR}")
    print(f"Bucket: {BUCKET}")
    print()
    
    # Verificar/crear bucket
    try:
        buckets = supabase.storage.list_buckets()
        bucket_names = [b.name for b in buckets]
        if BUCKET not in bucket_names:
            supabase.storage.create_bucket(BUCKET, options={"public": False})
            print(f"Bucket '{BUCKET}' creado")
    except Exception as e:
        print(f"Nota: {e}")
    
    # Recorrer archivos
    files_uploaded = 0
    for file_path in UPLOAD_DIR.rglob('*'):
        if file_path.is_file():
            # Ruta relativa para storage
            rel_path = file_path.relative_to(UPLOAD_DIR)
            storage_path = str(rel_path).replace('\\', '/')
            
            success = await upload_file(file_path, storage_path)
            if success:
                files_uploaded += 1
    
    print(f"\n✅ Completado: {files_uploaded} archivos subidos a {BUCKET}")

if __name__ == '__main__':
    asyncio.run(main())