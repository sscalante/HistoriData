import json
import logging
import os
from collections import defaultdict
from pathlib import Path
from typing import Optional

from app.config import FEEDBACK_PATH as FEEDBACK_PATH_CFG
from app.nlp.knowledge import kb

logger = logging.getLogger(__name__)

FEEDBACK_PATH = FEEDBACK_PATH_CFG
MIN_CORRECCIONES_RETRAIN = 50


class ActiveLearner:
    def __init__(self):
        self._feedback: list[dict] = []
        self._pending_learn: list[tuple[str, str, dict]] = []
        self._cargar()

    def _cargar(self):
        try:
            with open(str(FEEDBACK_PATH), "r", encoding="utf-8") as f:
                self._feedback = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            self._feedback = []

    def _guardar(self):
        try:
            FEEDBACK_PATH.parent.mkdir(parents=True, exist_ok=True)
            with open(str(FEEDBACK_PATH), "w", encoding="utf-8") as f:
                json.dump(self._feedback, f, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.error("No se pudo guardar feedback en %s: %s", FEEDBACK_PATH, e, exc_info=True)

    def registrar_correccion(self, documento_id: int, texto: str, accion: str, entity: dict):
        if entity is not None and not isinstance(entity, dict):
            entity = entity.model_dump() if hasattr(entity, "model_dump") else dict(entity)
        entity = entity or {}
        record = {
            "documento_id": documento_id,
            "texto": texto,
            "accion": accion,
            "entity": entity,
            "timestamp": str(__import__("datetime").datetime.now()),
        }
        self._feedback.append(record)
        self._guardar()

        tipo = entity.get("tipo", "desconocido")
        nombre = (entity.get("texto") or texto).strip()

        if accion == "confirmar":
            metadata = {"documento_id": documento_id, "confianza": entity.get("confianza", 0.9)}
            if nombre:
                self._pending_learn.append((tipo, nombre, metadata))
        elif accion == "corregir":
            if nombre:
                self._pending_learn.append((tipo, nombre, {"documento_id": documento_id, "fuente": "corregido"}))
        elif accion == "agregar":
            if nombre:
                self._pending_learn.append((tipo, nombre, {"documento_id": documento_id, "fuente": "agregado"}))
        elif accion == "eliminar":
            if nombre:
                kb.descartar(tipo, nombre)

        if len(self._pending_learn) >= MIN_CORRECCIONES_RETRAIN:
            self._entrenar()

    def obtener_estadisticas(self) -> dict:
        stats = defaultdict(lambda: {"confirmados": 0, "corregidos": 0, "eliminados": 0})
        for fb in self._feedback:
            accion = fb.get("accion", "")
            tipo = fb.get("entity", {}).get("tipo", "desconocido")
            if accion == "confirmar":
                stats[tipo]["confirmados"] += 1
            elif accion == "corregir":
                stats[tipo]["corregidos"] += 1
            elif accion == "eliminar":
                stats[tipo]["eliminados"] += 1
        return dict(stats)

    def _entrenar(self):
        for tipo, nombre, metadata in self._pending_learn:
            kb.aprender(tipo, nombre, metadata)
        self._pending_learn.clear()
        kb.recargar()
        self._guardar()


active_learner = ActiveLearner()
