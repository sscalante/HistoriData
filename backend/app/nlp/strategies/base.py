from abc import ABC, abstractmethod
from typing import Optional

from app.nlp.entidad_candidato import EntityCandidate


class Estrategia(ABC):
    @abstractmethod
    def extraer(self, texto: str, contexto: Optional[dict] = None) -> list[EntityCandidate]:
        pass

    def nombre(self) -> str:
        return self.__class__.__name__
