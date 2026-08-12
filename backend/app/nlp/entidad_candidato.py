from dataclasses import dataclass, field
from typing import Optional


@dataclass
class EntityCandidate:
    texto: str
    tipo: str
    confianza: float = 0.5
    frecuencia: int = 1
    contexto: Optional[str] = None
    estrategias: list[str] = field(default_factory=list)
    metadata: dict = field(default_factory=dict)
    offset: int = 0
    bloque_idx: int = 0
    normalizado: Optional[str] = None
