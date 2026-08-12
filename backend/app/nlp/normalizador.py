import re


class Normalizador:
    def __init__(self):
        self._cache = {}

    def normalizar(self, texto: str) -> str:
        if texto in self._cache:
            return self._cache[texto]

        original = texto
        texto = texto.strip()

        if texto.lower() in NO_ACENTUADAS:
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
            capitalizadas = []
            for p in palabras:
                if p.lower() in {"de", "del", "la", "las", "los", "el", "en", "y", "e", "o", "a", "por", "para", "con", "sin"}:
                    capitalizadas.append(p.lower())
                else:
                    capitalizadas.append(p.capitalize())
            return " ".join(capitalizadas)
        return texto

    def _corregir_acentos(self, texto: str) -> str:
        texto_lower = texto.lower().strip()
        if texto_lower in ACENTOS_CORREGIR:
            return ACENTOS_CORREGIR[texto_lower]
        return texto

    def _compactar_tratamientos(self, texto: str) -> str:
        for variante, normal in TRATAMIENTOS.items():
            texto = re.sub(rf"\b{re.escape(variante)}\b", normal, texto, flags=re.IGNORECASE)
        return texto


NO_ACENTUADAS = {"españa", "colombia", "venezuela", "méxico", "perú", "chile",
                 "argentina", "panamá", "cuba", "haití", "brasil", "ecuador"}

ACENTOS_CORREGIR = {
    "colombia": "Colombia",
    "españa": "España",
    "venezuela": "Venezuela",
    "méxico": "México",
    "perú": "Perú",
    "panamá": "Panamá",
    "cordova": "Córdova",
    "cordoba": "Córdoba",
    "bogotá": "Bogotá",
    "cartagena": "Cartagena",
    "cádiz": "Cádiz",
    "cádix": "Cádiz",
    "habana": "Habana",
    "santafé": "Santafé",
    "santa fé": "Santafé",
    "quilichao": "Quilichao",
    "caloto": "Caloto",
    "popayán": "Popayán",
    "quito": "Quito",
    "lima": "Lima",
}

TRATAMIENTOS = {
    "d.": "Don",
    "dª": "Doña",
    "sr.": "Señor",
    "sra.": "Señora",
    "dr.": "Doctor",
    "dra.": "Doctora",
    "cap.": "Capitán",
    "corl.": "Coronel",
    "tnte": "Teniente",
    "gral.": "General",
}

normalizador = Normalizador()
