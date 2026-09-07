"""Extrae tablas de Markdown como registros estructurados.

No altera el flujo NLP: las tablas se detectan sobre el markdown crudo
(ISSUE: markdown ha de preservarse en ``contenido_markdown``) y se almacenan
como JSON estructurado junto al documento.
"""

import re


def extraer_tablas(markdown: str) -> list[dict]:
    """Detecta tablas Markdown y las convierte en registros estructurados."""
    if not markdown:
        return []
    tablas = []
    lineas = markdown.splitlines()
    i = 0
    while i < len(lineas):
        linea = lineas[i].strip()
        if "|" in linea and not _es_separador(linea):
            encabezado = _parsear_fila(linea)
            # la siguiente línea debe ser el separador | --- |
            if encabezado and i + 1 < len(lineas) and _es_separador(lineas[i + 1]):
                encabezados = [h.strip().lower() for h in encabezado]
                filas = []
                j = i + 2
                while j < len(lineas) and "|" in lineas[j]:
                    fila = _parsear_fila(lineas[j])
                    if fila and len(fila) == len(encabezados) and not _es_separador(lineas[j]):
                        filas.append({h: v for h, v in zip(encabezados, fila)})
                    j += 1
                if filas:
                    tablas.append({
                        "encabezados": encabezados,
                        "filas": filas,
                        "n_filas": len(filas),
                    })
                i = j
                continue
        i += 1
    return tablas


def _es_separador(linea: str) -> bool:
    return bool(re.match(r"^\s*\|?[\s:\-|]+\|?\s*$", linea))


def _parsear_fila(linea: str) -> list[str]:
    """Divide una fila Markdown en celdas, ignorando los bordes."""
    s = linea.strip().strip("|").strip()
    if not s:
        return []
    return [c.strip() for c in s.split("|")]


def tabla_a_entidades(tablas: list[dict], tipos_validos: list[str] | None = None) -> list[dict]:
    """Convierte filas de tabla en candidatos de entidad (heurística simple).

    Reglas: columna llamada ``nombre``/``apellido`` → persona; ``cargo`` → cargo;
    ``lugar``/``ciudad`` → lugar; columna con valores 4 dígitos → fecha.
    """
    if not tipos_validos:
        tipos_validos = ["persona", "cargo", "lugar", "fecha"]
    candidatos = []
    for tabla in tablas:
        for fila in tabla["filas"]:
            for k, v in fila.items():
                v = (v or "").strip()
                if len(v) < 2 or not re.search(r"[a-záéíóúüñ]", v, re.IGNORECASE):
                    continue
                if re.match(r"^1[0-9]{3}$|^20[0-9]{2}$", v) and "fecha" in tipos_validos:
                    candidatos.append({"texto": v, "tipo": "fecha", "confianza": 0.85, "fuente": "tabla"})
                elif k in ("nombre", "apellido", "persona", "nombres") and "persona" in tipos_validos:
                    candidatos.append({"texto": v, "tipo": "persona", "confianza": 0.9, "fuente": "tabla"})
                elif k in ("cargo", "oficio", "puesto", "empleo") and "cargo" in tipos_validos:
                    candidatos.append({"texto": v, "tipo": "cargo", "confianza": 0.85, "fuente": "tabla"})
                elif k in ("lugar", "ciudad", "municipio", "parroquia", "provincia") and "lugar" in tipos_validos:
                    candidatos.append({"texto": v, "tipo": "lugar", "confianza": 0.85, "fuente": "tabla"})
    return candidatos
