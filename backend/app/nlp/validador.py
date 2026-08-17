import re
from app.nlp.knowledge import kb


class Validador:
    STOP = {"se", "su", "le", "lo", "la", "los", "las", "el", "ella", "ello",
            "usted", "yo", "tú", "nos", "os", "un", "una", "unas", "unos",
            "y", "e", "o", "a", "ante", "bajo", "con", "contra", "de", "del",
            "desde", "en", "entre", "hacia", "hasta", "para", "por", "según",
            "sin", "sobre", "tras", "que", "como", "más", "pero", "sino"}

    def validar(self, entity: dict) -> dict:
        texto = entity.get("texto", "")
        tipo = entity.get("tipo", "")
        confianza = entity.get("confianza", 0.0)

        if kb.es_descartado(tipo, texto):
            entity["confianza"] = 0.0
            entity["metadata"] = entity.get("metadata", {})
            entity["metadata"]["descartado"] = "blacklist"
            return entity

        if self._es_stop(texto):
            entity["confianza"] = 0.0
            entity["metadata"] = entity.get("metadata", {})
            entity["metadata"]["descartado"] = "stopword"
            return entity

        if not self._tiene_contenido(texto):
            entity["confianza"] = 0.0
            return entity

        if tipo == "persona":
            if self._es_solo_iniciales(texto):
                entity["confianza"] *= 0.3
            if self._es_solo_apellido(texto):
                entity["confianza"] *= 0.6

        if tipo == "lugar":
            if texto.lower().strip() in {k.lower() for k in kb.obtener_personas_conocidas()}:
                entity["confianza"] *= 0.3

        if confianza < 0.2:
            entity["metadata"] = entity.get("metadata", {})
            entity["metadata"]["descartado"] = "baja_confianza"

        return entity

    def _es_stop(self, texto: str) -> bool:
        return texto.lower().strip() in self.STOP

    def _tiene_contenido(self, texto: str) -> bool:
        return bool(re.search(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]{2,}", texto))

    def _es_solo_iniciales(self, texto: str) -> bool:
        return bool(re.match(r"^[A-Z]\.\s*[A-Z]\.?$", texto.strip()))

    def _es_solo_apellido(self, texto: str) -> bool:
        return len(texto.split()) == 1 and len(texto) > 2


validador = Validador()
