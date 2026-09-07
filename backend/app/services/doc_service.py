import logging
from pathlib import Path

from app.services.pdf_service import PdfService
from app.services import markitdown_service

logger = logging.getLogger(__name__)


class DocService:
    """Despachador de conversión de documentos.

    - PDF: se mantiene con pdf_inspector (ya funciona y produce Markdown);
      si el PDF resulta escaneado se intenta OCR estando disponible.
    - DOCX/DOC: se delegan a MarkItDown para que Word hable el mismo idioma
      (Markdown) en el pipeline, y se normaliza a texto plano para el NLP.
    - PPTX/XLSX/HTML/Markdown: MarkItDown, mismo flujo.
    """

    def __init__(self):
        self.pdf_service = PdfService()

    def procesar(self, ruta: str) -> dict:
        ext = Path(ruta).suffix.lower()
        if ext in (".docx", ".doc", ".pptx", ".xlsx", ".html", ".htm", ".md"):
            # .md: markitdown lo pasa prácticamente igual; el resto se convierte a Markdown.
            resultado = markitdown_service.procesar_word(ruta) if ext in (".docx", ".doc") \
                else self._procesar_markitdown(ruta)
            return resultado
        elif ext == ".pdf":
            resultado = self.pdf_service.procesar(ruta)
            # Normalizar el markdown del PDF a texto plano para el NLP,
            # conservando el markdown en crudo y los metadatos de OCR.
            if resultado.get("texto_completo"):
                resultado["markdown"] = resultado["texto_completo"]
                texto_plano = markitdown_service.markdown_a_texto(resultado["markdown"])
                resultado["texto_completo"] = texto_plano
                resultado["parrafos"] = [p.strip() for p in texto_plano.split("\n") if p.strip()]
            if resultado.get("requiere_ocr") and not resultado.get("texto_completo", "").strip():
                from app.services.ocr_service import extraer_texto_ocr
                paginas = resultado.get("paginas_sin_texto") or None
                texto_ocr = extraer_texto_ocr(ruta, paginas)
                if texto_ocr:
                    resultado["texto_completo"] = texto_ocr
                    resultado["parrafos"] = [p.strip() for p in texto_ocr.split("\n") if p.strip()]
                    resultado["ocr_aplicado"] = True
            return resultado
        return {"texto_completo": ""}

    def _procesar_markitdown(self, ruta: str) -> dict:
        from app.services import markitdown_service as mks
        try:
            markdown = mks.convertir_word_a_markdown(ruta)
        except Exception as e:
            logger.warning("MarkItDown falló en %s: %s", ruta, e, exc_info=True)
            markdown = ""
        texto = mks.markdown_a_texto(markdown)
        return {
            "texto_completo": texto,
            "parrafos": [p.strip() for p in texto.split("\n") if p.strip()],
            "markdown": markdown,
            "tablas": [],
        }
