import re
import logging
import unicodedata
from typing import Optional

from app.nlp.knowledge import kb

logger = logging.getLogger(__name__)


def _quitar_acentos(texto: str) -> str:
    nfkd = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in nfkd if not unicodedata.combining(c))


class RelacionExtractor:
    def __init__(self):
        self._verbos = None

    def _get_verbos(self) -> dict:
        if self._verbos is None:
            self._verbos = kb.obtener_verbos_historicos()
        return self._verbos

    def extraer_relaciones(self, texto: str, entidades: list[dict]) -> list[dict]:
        if len(entidades) < 2:
            return []

        verbos = self._get_verbos()
        if not verbos:
            return []

        verbos_planos = {}
        for categoria, lista in verbos.items():
            for v in lista:
                verbos_planos[v.lower()] = categoria

        verbos_sin_acentos = {}
        for verbo, cat in verbos_planos.items():
            verbos_sin_acentos[_quitar_acentos(verbo)] = (verbo, cat)

        relaciones = []
        entidades_con_pos = self._posiciones_entidades(texto, entidades)

        for i, ent_a in enumerate(entidades_con_pos):
            for ent_b in entidades_con_pos[i + 1:]:
                rel = self._buscar_relacion(texto, ent_a, ent_b, verbos_sin_acentos)
                if rel:
                    relaciones.append(rel)

        return relaciones

    def _posiciones_entidades(self, texto: str, entidades: list[dict]) -> list[dict]:
        resultado = []
        texto_lower = texto.lower()

        for ent in entidades:
            texto_ent = ent.get("texto", "")
            if not texto_ent or len(texto_ent) < 4:
                continue
            pos = texto_lower.find(texto_ent.lower())
            if pos == -1:
                continue
            resultado.append({
                "texto": texto_ent,
                "tipo": ent.get("tipo", ""),
                "inicio": pos,
                "fin": pos + len(texto_ent),
                "confianza": ent.get("confianza", 0),
            })

        resultado.sort(key=lambda e: (e["inicio"], -len(e["texto"])))

        filtradas = []
        for ent in resultado:
            es_substring = False
            for existente in filtradas:
                overlap = min(ent["fin"], existente["fin"]) - max(ent["inicio"], existente["inicio"])
                if overlap > 0 and len(ent["texto"]) <= len(existente["texto"]):
                    es_substring = True
                    break
            if not es_substring:
                filtradas.append(ent)

        return filtradas

    def _buscar_relacion(self, texto: str, ent_a: dict, ent_b: dict, verbos_planos: dict) -> Optional[dict]:
        inicio = ent_a["fin"]
        fin = ent_b["inicio"]

        if fin <= inicio or (fin - inicio) > 150:
            return None

        segmento = texto[inicio:fin].strip()
        if not segmento:
            return None

        segmento_lower = segmento.lower()
        segmento_sin_acentos = _quitar_acentos(segmento_lower)
        verbos_en_segmento = []

        for verbo_norm, (verbo_original, categoria) in verbos_planos.items():
            if verbo_norm in segmento_sin_acentos:
                verbos_en_segmento.append((verbo_original, categoria))

        if not verbos_en_segmento:
            return None

        verbo_match = max(verbos_en_segmento, key=lambda x: len(x[0]))

        return {
            "entidad_a": ent_a["texto"],
            "tipo_a": ent_a["tipo"],
            "entidad_b": ent_b["texto"],
            "tipo_b": ent_b["tipo"],
            "verbo": verbo_match[0],
            "categoria": verbo_match[1],
            "contexto": segmento[:200],
            "confianza": min(ent_a["confianza"], ent_b["confianza"]) * 0.8,
        }


relacion_extractor = RelacionExtractor()
