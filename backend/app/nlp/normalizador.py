import re
from app.nlp.knowledge import kb


class Normalizador:
    def __init__(self):
        self._cache = {}

    def normalizar(self, texto: str) -> str:
        if texto in self._cache:
            return self._cache[texto]

        original = texto
        texto = texto.strip()

        palabras_sin_acento = kb.obtener("palabras_sin_acento", set())
        if palabras_sin_acento and texto.lower() in {p.lower() for p in palabras_sin_acento}:
            texto = texto.title()

        texto = self._unificar_espacios(texto)
        texto = self._capitalizar(texto)
        texto = self._corregir_acentos(texto)
        texto = self._compactar_tratamientos(texto)

        self._cache[original] = texto
        return texto

    def _unificar_espacios(self, texto: str) -> str:
        return re.sub(r"\s+", " ", texto).strip()

    def _capitalizar(self, texto: str) -> str:
        if texto.isupper() and len(texto) > 3:
            palabras = texto.split()
            preposiciones = {"de", "del", "la", "las", "los", "el", "en", "y", "e", "o", "a", "por", "para", "con", "sin", "al", "un", "una", "uno", "unos", "unas", "que", "como", "más", "pero", "sino"}
            capitalizadas = []
            for p in palabras:
                if p.lower() in preposiciones:
                    capitalizadas.append(p.lower())
                else:
                    capitalizadas.append(p.capitalize())
            return " ".join(capitalizadas)
        return texto

    def _corregir_acentos(self, texto: str) -> str:
        correcciones = kb.obtener("correcciones_acentos", {})
        texto_lower = texto.lower().strip()
        if texto_lower in correcciones:
            return correcciones[texto_lower]
        return texto

    def _compactar_tratamientos(self, texto: str) -> str:
        abreviaturas = kb.obtener("abreviaturas", {})
        for abrev, completo in abreviaturas.items():
            if len(abrev) <= 4:
                texto = re.sub(rf"\b{re.escape(abrev)}\b", completo, texto, flags=re.IGNORECASE)
        return texto


normalizador = Normalizador()
