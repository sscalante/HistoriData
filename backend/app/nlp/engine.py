import logging
import threading
from typing import Optional

from app.nlp.entidad_candidato import EntityCandidate
from app.nlp.strategies.titulo_nombre import EstrategiaTituloNombre
from app.nlp.strategies.mayusculas_consecutivas import EstrategiaMayusculasConsecutivas
from app.nlp.strategies.diccionario import EstrategiaDiccionario
from app.nlp.strategies.cargo import EstrategiaCargo
from app.nlp.strategies.institucion import EstrategiaInstitucion
from app.nlp.strategies.lugar import EstrategiaLugar
from app.nlp.strategies.fecha import EstrategiaFecha
from app.nlp.strategies.evento import EstrategiaEvento
from app.nlp.strategies.concepto import EstrategiaConcepto
from app.nlp.strategies.ner import EstrategiaNER
from app.nlp.fusionador import fusionar
from app.nlp.resolvedor import resolver
from app.nlp.validador import validador
from app.nlp.normalizador import normalizador
from app.nlp.chunking.chunker import chunk_texto

logger = logging.getLogger(__name__)


class EngineNLP:
    def __init__(self, modelo_spacy=None):
        self.estrategias = [
            EstrategiaDiccionario(),
            EstrategiaTituloNombre(),
            EstrategiaCargo(),
            EstrategiaInstitucion(),
            EstrategiaLugar(),
            EstrategiaFecha(),
            EstrategiaEvento(),
            EstrategiaConcepto(),
            EstrategiaMayusculasConsecutivas(),
        ]
        self._spacy_estrategia = EstrategiaNER(modelo_spacy)
        self._spacy_activa = False
        self._lock = threading.RLock()

    def set_modelo_spacy(self, modelo):
        with self._lock:
            self._spacy_estrategia.set_modelo(modelo)
            if not self._spacy_activa:
                self.estrategias.append(self._spacy_estrategia)
                self._spacy_activa = True
                logger.info("EstrategiaNER agregada al pipeline de extracción")

    def extraer(self, texto: str, chunk: bool = True) -> list[dict]:
        todos: list[EntityCandidate] = []
        if chunk and len(texto) > 3000:
            chunks = list(chunk_texto(texto))
            for c in chunks:
                candidatos = self._ejecutar_estrategias(c["texto"], {"bloque": c["idx"]})
                for cand in candidatos:
                    cand.bloque_idx = c["idx"]
                    cand.offset = c["offset"] + cand.offset
                todos.extend(candidatos)
        else:
            todos.extend(self._ejecutar_estrategias(texto))

        fusionados = fusionar(todos, texto)
        entidades = []
        for ent in fusionados:
            ent = validador.validar(ent, texto)
            if ent.get("confianza", 0) < 0.2:
                continue
            ent["texto"] = normalizador.normalizar(ent["texto"])
            ent = resolver(ent)
            entidades.append(ent)

        entidades.sort(key=lambda e: e.get("confianza", 0), reverse=True)
        return entidades

    def _ejecutar_estrategias(self, texto: str, contexto: Optional[dict] = None) -> list[EntityCandidate]:
        todos: list[EntityCandidate] = []
        with self._lock:
            estrategias = list(self.estrategias)
        for estrategia in estrategias:
            try:
                candidatos = estrategia.extraer(texto, contexto)
                todos.extend(candidatos)
            except Exception as e:
                logger.warning("Estrategia %s falló: %s", estrategia.nombre(), e, exc_info=True)
                continue
        return todos


engine = EngineNLP()
