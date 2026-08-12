import re
from typing import Generator


TAMANO_BLOQUE = 5000
SOLAPAMIENTO = 500


def chunk_texto(texto: str, tamano: int = TAMANO_BLOQUE, solape: int = SOLAPAMIENTO) -> Generator[dict, None, None]:
    if not texto:
        return

    parrafos = re.split(r"\n\s*\n", texto)
    buffer = ""
    idx = 0

    for parrafo in parrafos:
        parrafo = parrafo.strip()
        if not parrafo:
            continue

        if len(buffer) + len(parrafo) < tamano:
            if buffer:
                buffer += "\n\n"
            buffer += parrafo
        else:
            if buffer:
                yield {"idx": idx, "texto": buffer, "offset": max(0, idx * (tamano - solape))}
                idx += 1
                buffer = buffer[-solape:] if solape > 0 else ""

            if len(parrafo) > tamano:
                for inicio in range(0, len(parrafo), tamano - solape):
                    chunk = parrafo[inicio:inicio + tamano]
                    if chunk.strip():
                        yield {"idx": idx, "texto": chunk, "offset": inicio}
                        idx += 1
            else:
                if buffer:
                    buffer += "\n\n"
                buffer += parrafo

    if buffer.strip():
        yield {"idx": idx, "texto": buffer, "offset": idx * (tamano - solape)}
