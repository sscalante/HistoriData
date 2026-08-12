import os
import shutil
from pathlib import Path
from typing import Optional

from app.config import DATA_PATH


def guardar_archivo(contenido: bytes, nombre: str, subdir: str = "uploads") -> Optional[str]:
    try:
        directorio = DATA_PATH / subdir
        directorio.mkdir(parents=True, exist_ok=True)
        ruta = directorio / nombre
        with open(str(ruta), "wb") as f:
            f.write(contenido)
        return str(ruta)
    except Exception:
        return None


def eliminar_archivo(ruta: str) -> bool:
    try:
        if os.path.exists(ruta):
            os.remove(ruta)
            return True
        return False
    except Exception:
        return False


def copiar_archivo(origen: str, destino: str) -> bool:
    try:
        Path(destino).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(origen, destino)
        return True
    except Exception:
        return False


def listar_archivos(subdir: str = "uploads") -> list[dict]:
    directorio = DATA_PATH / subdir
    if not directorio.exists():
        return []
    archivos = []
    for f in directorio.iterdir():
        if f.is_file():
            archivos.append({
                "nombre": f.name,
                "ruta": str(f),
                "tamano_bytes": f.stat().st_size,
                "modificado": f.stat().st_mtime,
            })
    archivos.sort(key=lambda x: x["modificado"], reverse=True)
    return archivos
