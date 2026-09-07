"""OCR sencillo para PDF escaneado, opcional.

Usa pypdfium2 para rasterizar páginas y Tesseract (si está instalado) vía
pytesseract para extraer texto. Si Tesseract no está disponible, el pipeline
sigue devolviendo ``requiere_ocr`` como antes.
"""

import logging
from pathlib import Path
from typing import List

logger = logging.getLogger(__name__)


def _tesseract_disponible() -> bool:
    try:
        import pytesseract
        from shutil import which
        if pytesseract.pytesseract.tesseract_cmd and Path(str(pytesseract.pytesseract.tesseract_cmd)).exists():
            return True
        return bool(which("tesseract"))
    except Exception:
        return False


def extraer_texto_ocr(ruta_pdf: str, paginas: List[int] | None = None, dpi: int = 250) -> str:
    """Extrae texto de un PDF escaneado. Devuelve '' si no hay motor OCR."""
    if not Path(ruta_pdf).exists() or not _tesseract_disponible():
        return ""
    try:
        import pypdfium2 as pdfium
        import pytesseract
    except ImportError:
        logger.warning("Faltan dependencias OCR: pypdfium2 / pytesseract")
        return ""

    texto: List[str] = []
    try:
        pdf = pdfium.PdfDocument(ruta_pdf)
        indices = paginas if paginas else range(len(pdf))
        for i in indices:
            page = pdf[i]
            bitmap = page.render(scale=dpi / 72)
            imagen = bitmap.to_pil()
            texto_pagina = pytesseract.image_to_string(imagen, lang="spa+eng")
            if texto_pagina.strip():
                texto.append(f"--- Página {i + 1} ---\n{texto_pagina.strip()}")
        pdf.close()
    except Exception as e:
        logger.warning("Error OCR en %s: %s", ruta_pdf, e, exc_info=True)
        return ""
    return "\n\n".join(texto).strip()
