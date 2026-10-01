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

    # Palabras frecuentes al inicio de frase que no son entidades
    INICIO_FRASE = {
        "después", "entonces", "llama", "deja", "fueron", "nosotros",
        "este", "estos", "estas", "corrían", "corrian", "mientras",
        "hombres", "memoria", "folio", "dentro", "vuelve", "unido",
        "esos", "esas", "según", "poco", "mucho", "allí", "aquel",
        "aquella", "aquellos", "aquellas", "también", "asi", "así",
        "cada", "todo", "toda", "todos", "todas", "varios", "varias",
        "otras", "otros", "otro", "otra", "grande", "nuevo", "nueva",
        "mismo", "misma", "después", "según", "tal", "cual", "cuales",
        "rey", "dios", "jamás", "vuestra", "vuestras", "nuestro", "nuestra",
        "nuestros", "nuestras", "vuestro", "vuestras",
    }

    # Terminaciones típicas de verbo en pasado/progresivo
    _VERBO_RE = re.compile(
        r"\b\w+(?:ó|aron|ieron|aran|eran|aban|aba|ían|arán|erán|irán|ando|endo)\b",
        re.IGNORECASE,
    )

    # Palabras institucionales/colectivas que no son personas
    INSTITUCIONAL = {
        "batallón", "milicias", "junta", "cabildo", "guarnición",
        "compañía", "ejército", "tropas", "ministerio", "cabildo",
        "comandancia", "escuela", "colegio", "convento", "parroquia",
    }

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

        # Limpieza de bordes: artículos/preposiciones al inicio/fin
        texto = self._limpiar_bordes(texto)
        entity["texto"] = texto

        if not self._tiene_contenido(texto):
            entity["confianza"] = 0.0
            return entity

        # 1. Tokens de inicio de frase frecuentes → descartar
        token_l = texto.lower().strip()
        if len(texto.split()) == 1 and token_l in self.INICIO_FRASE:
            entity["confianza"] = 0.0
            entity["metadata"] = entity.get("metadata", {})
            entity["metadata"]["descartado"] = "inicio_frase"
            return entity

        # 2. Fragmentos con verbos (oraciones, no entidades)
        if len(texto.split()) >= 2 and self._contiene_verbo(texto):
            penalizacion = 0.5 if tipo == "evento" else 0.3
            entity["confianza"] *= penalizacion
            entity["metadata"] = entity.get("metadata", {})
            entity["metadata"]["penalizado"] = "fragmento_verbal"

        # 3. Reclasificación: lugar → persona (si coincide con nombre conocido)
        if tipo == "lugar":
            if self._es_persona_conocida(texto):
                entity["tipo"] = "persona"
                entity["confianza"] = min(0.95, confianza * 1.2)
                entity["metadata"] = entity.get("metadata", {})
                entity["metadata"]["reclasificado"] = "persona_conocida"
                entity["normalizado"] = self._normalizar_persona(texto)
            elif token_l.startswith("cabildo") or token_l.startswith("junta"):
                # "cabildo(s)"/"junta" son instituciones, no lugares
                entity["tipo"] = "institucion"
                entity["metadata"] = entity.get("metadata", {})
                entity["metadata"]["reclasificado"] = "institucion"
            else:
                # Penalizamos ya existente
                if texto.lower().strip() in {k.lower() for k in kb.obtener_personas_conocidas()}:
                    entity["confianza"] *= 0.3
                # Tokens sueltos que no figuran en el diccionario de lugares
                if len(texto.split()) == 1 and token_l not in {k.lower() for k in kb.obtener_lugares()}:
                    entity["confianza"] *= 0.85

        if tipo == "persona":
            if self._es_solo_iniciales(texto):
                entity["confianza"] *= 0.3
            if self._es_solo_apellido(texto):
                entity["confianza"] *= 0.6
            # Palabra institucional en persona multi-palabra → penalizar
            if any(p in self.INSTITUCIONAL for p in token_l.split()):
                entity["confianza"] *= 0.4
                entity["metadata"] = entity.get("metadata", {})
                entity["metadata"]["penalizado"] = "palabra_institucional"

        # 4. Conceptos que empiezan con stopword (fragmentos NER tipo "El paso de Funes")
        if entity.get("tipo") == "concepto" and texto.split() and texto.split()[0].lower() in self.STOP | {"uno", "algo", "alguien"}:
            entity["confianza"] *= 0.8
            entity["metadata"] = entity.get("metadata", {})
            entity["metadata"]["penalizado"] = "inicio_stopword"

        # A2: desambiguación por co-ocurrencia de tipos
        if tipo and texto_documento:
            self._desambiguar(entity, texto_documento)

        if entity.get("confianza", 0.0) < 0.2:
            entity["metadata"] = entity.get("metadata", {})
            entity["metadata"]["descartado"] = "baja_confianza"
            entity["confianza"] = 0.0

        return entity

    def _limpiar_bordes(self, texto: str) -> str:
        """Quita artículos/preposiciones al inicio y conectores colgantes al final."""
        t = re.sub(r"^(?:el|la|los|las|un|una|unos|unas|de|del|en)\s+", "", texto, flags=re.IGNORECASE)
        t = re.sub(r"\s+(?:de|del|de\s+la|de\s+los|de\s+las|a|en|que|y)$", "", t, flags=re.IGNORECASE)
        return t.strip()

    def _es_stop(self, texto: str) -> bool:
        return texto.lower().strip() in self.STOP

    def _tiene_contenido(self, texto: str) -> bool:
        return bool(re.search(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]{2,}", texto))

    def _es_solo_iniciales(self, texto: str) -> bool:
        return bool(re.match(r"^[A-Z]\.\s*[A-Z]\.?$", texto.strip()))

    def _es_solo_apellido(self, texto: str) -> bool:
        return len(texto.split()) == 1 and len(texto) > 2

    def _contiene_verbo(self, texto: str) -> bool:
        """Detecta si el texto contiene palabras con terminaciones verbales."""
        return bool(self._VERBO_RE.search(texto))

    def _es_persona_conocida(self, texto: str) -> bool:
        """Verifica si el texto coincide con nombre/variante de persona conocida."""
        t = texto.lower().strip()
        personas = kb.obtener_personas_conocidas()
        if t in {k.lower() for k in personas}:
            return True
        # Verificar si es un token del nombre (ej: "Bolívar" o "Santander")
        if len(texto.split()) == 1:
            for nombre in personas:
                for token in nombre.split():
                    if t == token.lower():
                        return True
        return False

    def _normalizar_persona(self, texto: str) -> str:
        """Busca la forma canónica de la persona conocida."""
        t = texto.lower().strip()
        personas = kb.obtener_personas_conocidas()
        for nombre, datos in personas.items():
            if t == nombre.lower() or t in [v.lower() for v in datos.get("variantes", [])]:
                return nombre
        return texto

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
