import json
import logging
import os
import re
from typing import Optional

from app.config import KB_PATH, KB_MODULOS_PATH

logger = logging.getLogger(__name__)


class KnowledgeBase:
    def __init__(self):
        self._cache = None
        self._modulos_activos = []
        self._cargar()

    def _cargar(self):
        if self._cache is not None:
            return self._cache
        try:
            with open(KB_PATH, "r", encoding="utf-8") as f:
                self._cache = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            self._cache = {}
        self._cargar_modulos()
        return self._cache

    def _cargar_modulos(self):
        if not os.path.exists(KB_MODULOS_PATH):
            return
        for archivo in os.listdir(KB_MODULOS_PATH):
            if not archivo.endswith(".json"):
                continue
            nombre_modulo = archivo.replace(".json", "")
            if nombre_modulo in self._modulos_activos:
                continue
            try:
                ruta = os.path.join(KB_MODULOS_PATH, archivo)
                with open(ruta, "r", encoding="utf-8") as f:
                    modulo = json.load(f)
                self._fusionar_modulo(modulo)
                self._modulos_activos.append(nombre_modulo)
            except Exception as e:
                logger.warning("No se pudo cargar módulo KB '%s': %s", archivo, e)

    def _fusionar_modulo(self, modulo: dict):
        if not self._cache:
            self._cache = {}
        for clave, valor in modulo.items():
            if clave in ("aprendido", "descartados"):
                continue
            if clave not in self._cache:
                self._cache[clave] = valor
            elif isinstance(self._cache[clave], list) and isinstance(valor, list):
                existentes = set(str(v).lower() for v in self._cache[clave])
                for item in valor:
                    if str(item).lower() not in existentes:
                        self._cache[clave].append(item)
            elif isinstance(self._cache[clave], dict) and isinstance(valor, dict):
                self._cache[clave].update(valor)

    def recargar(self):
        self._cache = None
        self._modulos_activos = []
        self._cargar()

    def _guardar(self):
        ruta = str(KB_PATH)
        try:
            import shutil
            if os.path.exists(ruta):
                shutil.copy2(ruta, ruta + ".bak")
            with open(ruta, "w", encoding="utf-8") as f:
                json.dump(self._cache, f, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.error("No se pudo guardar knowledge_base en %s: %s", ruta, e, exc_info=True)

    def obtener(self, clave: str, default=None):
        return self._cache.get(clave, default) if self._cache else default

    def expandir_abreviatura(self, texto: str) -> str:
        kb = self._cargar()
        for abrev, completo in kb.get("abreviaturas", {}).items():
            texto = re.sub(rf"\b{re.escape(abrev)}\b", completo, texto)
        return texto

    def obtener_tratamientos(self) -> list[str]:
        return self._cache.get("tratamientos", []) if self._cache else []

    def obtener_cargos(self) -> dict:
        return self._cache.get("cargos", {}) if self._cache else {}

    def es_cargo(self, palabra: str) -> bool:
        cargos = self.obtener_cargos()
        p = palabra.lower().strip()
        if p in cargos:
            return True
        for nombre, datos in cargos.items():
            if p == nombre.lower():
                return True
            for v in datos.get("variantes", []):
                if p == v.lower():
                    return True
        return False

    def normalizar_cargo(self, texto: str) -> Optional[str]:
        cargos = self.obtener_cargos()
        t = texto.lower().strip()
        for nombre, datos in cargos.items():
            if t == nombre.lower():
                return nombre
            for v in datos.get("variantes", []):
                if t == v.lower():
                    return nombre
        return None

    def obtener_personas_conocidas(self) -> dict:
        kb = self._cargar()
        personas = dict(kb.get("personas_conocidas", {}))
        for t, datos in kb.get("aprendido", {}).get("personas", {}).items():
            if datos["nombre"] not in personas and datos["nombre"].lower() not in {k.lower() for k in personas}:
                personas[datos["nombre"]] = {"variantes": [], "cargos": [], "fuente": "aprendido", "frecuencia": datos.get("frecuencia", 1)}
        return personas

    def obtener_instituciones(self) -> dict:
        kb = self._cargar()
        insts = dict(kb.get("instituciones", {}))
        for t, datos in kb.get("aprendido", {}).get("instituciones", {}).items():
            if t not in {k.lower() for k in insts}:
                insts[datos["nombre"]] = {"fuente": "aprendido", "frecuencia": datos.get("frecuencia", 1)}
        return insts

    def obtener_lugares(self) -> dict:
        kb = self._cargar()
        lugares = dict(kb.get("lugares", {}))
        for t, datos in kb.get("aprendido", {}).get("lugares", {}).items():
            if t not in {k.lower() for k in lugares}:
                lugares[datos["nombre"]] = {"fuente": "aprendido", "frecuencia": datos.get("frecuencia", 1)}
        return lugares

    def obtener_verbos_historicos(self) -> dict:
        return self._cache.get("verbos_historicos", {}) if self._cache else {}

    def obtener_formas_coloniales(self) -> dict:
        return self._cache.get("formas_coloniales", {}) if self._cache else {}

    def obtener_sinonimos(self) -> dict:
        return self._cache.get("sinonimos", {}) if self._cache else {}

    def obtener_palabras_clave_contexto(self) -> dict:
        return self._cache.get("palabras_clave_contexto", {}) if self._cache else {}

    def obtener_eventos_historicos(self) -> list:
        return self._cache.get("eventos_historicos", []) if self._cache else []

    def obtener_conceptos_historicos(self) -> list:
        return self._cache.get("conceptos_historicos", []) if self._cache else []

    def aprender(self, tipo: str, nombre: str, metadata: dict = None):
        kb = self._cargar()
        if "aprendido" not in kb:
            kb["aprendido"] = {}
        if tipo not in kb["aprendido"]:
            kb["aprendido"][tipo] = {}
        aprendidas = kb["aprendido"][tipo]
        clave = nombre.lower().strip()
        if clave in aprendidas:
            aprendidas[clave]["frecuencia"] = aprendidas[clave].get("frecuencia", 1) + 1
        else:
            entry = {"nombre": nombre, "frecuencia": 1}
            if metadata:
                entry.update(metadata)
            aprendidas[clave] = entry
        self._guardar()

    def aprender_lote(self, tipo: str, nombres: list):
        for n in nombres:
            if isinstance(n, str) and n.strip():
                self.aprender(tipo, n.strip())
            elif isinstance(n, dict):
                nombre = n.get("nombre") or n.get("titulo") or n.get("termino") or ""
                if nombre.strip():
                    self.aprender(tipo, nombre.strip())

    def descartar(self, tipo: str, texto: str):
        kb_data = self._cargar()
        clave = texto.lower().strip()
        if not clave:
            return
        if "descartados" not in kb_data:
            kb_data["descartados"] = {}
        entry = kb_data["descartados"].setdefault(clave, {"tipos": [], "frecuencia": 0})
        if tipo and tipo not in entry["tipos"]:
            entry["tipos"].append(tipo)
        entry["frecuencia"] = entry.get("frecuencia", 0) + 1
        self._guardar()
        self.recargar()

    def es_descartado(self, tipo: str, texto: str) -> bool:
        kb_data = self._cargar()
        clave = texto.lower().strip()
        entry = (kb_data or {}).get("descartados", {}).get(clave)
        if not entry:
            return False
        tipos = entry.get("tipos") or []
        return not tipos or tipo in tipos

    def cargar_modulo(self, nombre: str) -> bool:
        ruta = os.path.join(KB_MODULOS_PATH, f"{nombre}.json")
        if not os.path.exists(ruta):
            return False
        try:
            with open(ruta, "r", encoding="utf-8") as f:
                modulo = json.load(f)
            self._fusionar_modulo(modulo)
            if nombre not in self._modulos_activos:
                self._modulos_activos.append(nombre)
            self._guardar()
            return True
        except Exception as e:
            logger.error("Error cargando módulo '%s': %s", nombre, e)
            return False

    def listar_modulos_disponibles(self) -> list[dict]:
        modulos = []
        if not os.path.exists(KB_MODULOS_PATH):
            return modulos
        for archivo in os.listdir(KB_MODULOS_PATH):
            if not archivo.endswith(".json"):
                continue
            nombre = archivo.replace(".json", "")
            try:
                ruta = os.path.join(KB_MODULOS_PATH, archivo)
                with open(ruta, "r", encoding="utf-8") as f:
                    data = json.load(f)
                modulos.append({
                    "nombre": nombre,
                    "descripcion": data.get("descripcion", ""),
                    "activo": nombre in self._modulos_activos,
                    "personas": len(data.get("personas_conocidas", {})),
                    "lugares": len(data.get("lugares", {})),
                    "instituciones": len(data.get("instituciones", {})),
                    "eventos": len(data.get("eventos_historicos", [])),
                    "conceptos": len(data.get("conceptos_historicos", [])),
                })
            except Exception:
                modulos.append({"nombre": nombre, "descripcion": "Error al leer", "activo": False})
        return modulos


kb = KnowledgeBase()
