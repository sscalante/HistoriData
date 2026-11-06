import re
from collections import Counter
from app.nlp.knowledge import kb


class Validador:
    STOP = {"se", "su", "le", "lo", "la", "los", "las", "el", "ella", "ello",
            "usted", "yo", "tú", "nos", "os", "un", "una", "unas", "unos",
            "y", "e", "o", "a", "ante", "bajo", "con", "contra", "de", "del",
            "desde", "en", "entre", "hacia", "hasta", "para", "por", "según",
            "sin", "sobre", "tras", "que", "como", "más", "pero", "sino"}

    # Tokens que por contexto histórico suelen ser ambiguos (lugar vs persona)
    AMBIGUOS = {"pasto", "bolívar", "caldas", "cauca", "popayán", "cartagena"}

    def validar(self, entity: dict, texto_documento: str = "") -> dict:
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

        # A2: desambiguación por co-ocurrencia de tipos
        if tipo and texto_documento:
            self._desambiguar(entity, texto_documento)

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

    def _desambiguar(self, entity: dict, texto_documento: str) -> None:
        """Si el texto de una entidad es ambiguo, decide el tipo según
        los tipos de entidades que co-ocurren en su ventana de contexto."""
        texto = entity.get("texto", "")
        tipo = entity.get("tipo", "")
        token = texto.strip().lower()
        if token not in self.AMBIGUOS:
            return
        ventana = 200
        pos = texto_documento.lower().find(token)
        if pos == -1:
            return
        ctx = texto_documento[max(0, pos - ventana):pos + len(token) + ventana].lower()
        tipos_en_ventana = [t for t in ("persona", "lugar", "cargo", "institucion")
                            if t in ctx]
        if tipos_en_ventana:
            ganador = Counter(tipos_en_ventana).most_common(1)[0][0]
            if ganador != tipo:
                entity["tipo"] = ganador
                entity["metadata"] = entity.get("metadata", {})
                entity["metadata"]["desambiguado"] = ganador


validador = Validador()
