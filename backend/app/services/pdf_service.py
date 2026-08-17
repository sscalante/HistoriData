import logging
from pathlib import Path

logger = logging.getLogger(__name__)

TIPOS_SIN_TEXTO = {"scanned", "image_based"}


class PdfService:
    def procesar(self, ruta: str) -> dict:
        if not ruta or not Path(ruta).exists():
            return {"texto_completo": "", "parrafos": [], "pdf_type": "error", "error": "Archivo no encontrado"}

        try:
            import pdf_inspector
        except ImportError:
            logger.error("pdf-inspector no está instalado (pip install pdf-inspector)")
            return {"texto_completo": "", "parrafos": [], "pdf_type": "error", "error": "pdf-inspector no instalado"}

        try:
            resultado = pdf_inspector.process_pdf(ruta)
        except Exception as e:
            logger.warning("Error procesando PDF %s: %s", ruta, e, exc_info=True)
            return {"texto_completo": "", "parrafos": [], "pdf_type": "error", "error": str(e)}

        pdf_type = getattr(resultado, "pdf_type", "unknown") or "unknown"
        paginas_sin_texto = list(getattr(resultado, "pages_needing_ocr", []) or [])
        requiere_ocr = bool(paginas_sin_texto) or pdf_type in TIPOS_SIN_TEXTO

        markdown = getattr(resultado, "markdown", None) or ""
        parrafos = [p.strip() for p in markdown.split("\n") if p.strip()]

        return {
            "texto_completo": markdown,
            "parrafos": parrafos,
            "pdf_type": pdf_type,
            "requiere_ocr": requiere_ocr,
            "confianza": getattr(resultado, "confidence", None),
            "paginas": getattr(resultado, "page_count", 0),
            "paginas_sin_texto": paginas_sin_texto,
            "paginas_con_tablas": list(getattr(resultado, "pages_with_tables", []) or []),
            "paginas_con_columnas": list(getattr(resultado, "pages_with_columns", []) or []),
            "tiene_errores_encoding": bool(getattr(resultado, "has_encoding_issues", False)),
        }
