"""Conversión de documentos Word (DOCX/DOC) a Markdown con MarkItDown.

El objetivo es que Word "hable" el mismo idioma del pipeline (Markdown) que
ya usa la ruta de PDF, sin cambiar el comportamiento que ya funciona bien.
Incluye `markdown_a_texto` para derivar texto plano limpio de cara al NLP.
"""

import logging
import subprocess
import tempfile
from pathlib import Path

logger = logging.getLogger(__name__)

_md = None


def _get_markitdown():
    """Inicializa perezosamente el singleton de MarkItDown."""
    global _md
    if _md is None:
        from markitdown import MarkItDown
        _md = MarkItDown()
    return _md


def convertir_word_a_markdown(ruta: str) -> str:
    """Convierte un archivo .docx (o .doc previamente convertido) a Markdown."""
    md = _get_markitdown()
    resultado = md.convert_local(str(ruta))
    return resultado.text_content or ""


def _doc_a_docx(ruta_doc: str, destino_dir: str) -> str:
    """Convierte un .doc legacy a .docx usando Word COM (Windows)."""
    destino = str(Path(destino_dir) / (Path(ruta_doc).stem + ".docx"))
    ps_script = f"""
$word = New-Object -ComObject Word.Application
$word.Visible = $false
try {{
    $doc = $word.Documents.Open('{ruta_doc.replace("'", "''")}')
    $doc.SaveAs2('{destino.replace("'", "''")}', 16)
    $doc.Close()
}} finally {{
    $word.Quit()
    [System.Runtime.Interopservices.Marshal]::ReleaseComObject($word) | Out-Null
}}
"""
    resultado = subprocess.run(
        ["powershell", "-NoProfile", "-Command", ps_script],
        capture_output=True, text=True, timeout=60, check=False,
    )
    if resultado.returncode == 0 and Path(destino).exists():
        return destino
    raise RuntimeError("No se pudo convertir .doc a .docx con Word")


def procesar_word(ruta: str) -> dict:
    """Procesa .docx/.doc con MarkItDown. Devuelve el contrato estándar del pipeline."""
    ext = Path(ruta).suffix.lower()
    try:
        if ext == ".doc":
            with tempfile.TemporaryDirectory() as tmp:
                try:
                    ruta_docx = _doc_a_docx(ruta, tmp)
                    markdown = convertir_word_a_markdown(ruta_docx)
                except Exception as e:
                    logger.warning("Conversión .doc->.docx falló (%s); usando fallback olefile", e)
                    return _fallback_doc_legacy(ruta)
        else:
            markdown = convertir_word_a_markdown(ruta)
    except Exception as e:
        logger.warning("MarkItDown falló en %s: %s", ruta, e, exc_info=True)
        markdown = ""

    texto_plano = markdown_a_texto(markdown)
    parrafos = [p.strip() for p in texto_plano.split("\n") if p.strip()]
    return {
        "texto_completo": texto_plano,
        "parrafos": parrafos,
        "markdown": markdown,
        "tablas": [],
    }


def _fallback_doc_legacy(ruta: str) -> dict:
    """Último recurso para .doc si Word COM no está disponible."""
    try:
        import olefile
        ole = olefile.OleFileIO(ruta)
        texto = ""
        for stream_name in ("WordDocument", "1Table"):
            if ole.exists(stream_name):
                try:
                    data = ole.openstream(stream_name).read()
                    texto = data.decode("utf-16-le", errors="ignore")
                    texto = "".join(c for c in texto if c.isprintable() or c in "\n\r\t")
                    if texto.strip():
                        break
                except Exception:
                    continue
        ole.close()
    except Exception:
        texto = ""
    parrafos = [p for p in texto.split("\n") if p.strip()]
    return {
        "texto_completo": texto.strip(),
        "parrafos": parrafos,
        "markdown": "",
        "tablas": [],
    }


def markdown_a_texto(markdown: str) -> str:
    """Convierte Markdown a texto plano normalizado para el motor NLP.

    Elimina la sintaxis de marcado (encabezados, negritas, cursivas, enlaces,
    imágenes, marcadores de lista) y mantiene las tablas como filas de texto.
    """
    if not markdown:
        return ""

    import re

    texto = markdown

    # Bloques de código -> conservar contenido
    texto = re.sub(r"```[a-zA-Z]*\n(.*?)```", r"\1", texto, flags=re.DOTALL)
    texto = re.sub(r"`([^`]*)`", r"\1", texto)

    # Imágenes ![alt](src) -> alt ; Enlaces [texto](url) -> texto
    texto = re.sub(r"!\[([^\]]*)\]\([^)]*\)", r"\1", texto)
    texto = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", texto)

    lineas = []
    for linea in texto.splitlines():
        l = linea.rstrip()

        # Encabezados: quitar los '#' iniciales
        l = re.sub(r"^\s{0,3}#{1,6}\s*", "", l)

        # Separadores de tabla markdown: | --- | --- |
        if re.match(r"^\s*\|?[\s:\-|]+\|?\s*$", l) and "|" in l:
            continue

        # Filas de tabla -> celdas separadas por espacio
        if "|" in l:
            celdas = [c.strip() for c in l.strip("|").split("|")]
            l = " ".join(c for c in celdas if c)

        # Marcadores de lista: '-', '*', '+', '1.'
        l = re.sub(r"^\s*[-*+]\s+", "", l)
        l = re.sub(r"^\s*\d+\.\s+", "", l)

        # Negritas/cursivas: quitar asteriscos/guiones bajos
        l = re.sub(r"\*\*([^*]+)\*\*", r"\1", l)
        l = re.sub(r"__([^_]+)__", r"\1", l)
        l = re.sub(r"(?<!\w)\*([^*]+)\*(?!\w)", r"\1", l)
        l = re.sub(r"(?<!\w)_([^_]+)_(?!\w)", r"\1", l)

        # Citas '>'
        l = re.sub(r"^\s*>\s?", "", l)

        lineas.append(l)

    # Compactar saltos de línea múltiples
    resultado = "\n".join(lineas)
    resultado = re.sub(r"\n{3,}", "\n\n", resultado)
    return resultado.strip()
