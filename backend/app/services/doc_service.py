import subprocess
import tempfile
import os
from pathlib import Path
from docx import Document

from app.services.pdf_service import PdfService


class DocService:
    def __init__(self):
        self.pdf_service = PdfService()

    def procesar(self, ruta: str) -> dict:
        ext = Path(ruta).suffix.lower()
        if ext == ".docx":
            return self._procesar_docx(ruta)
        elif ext == ".doc":
            return self._procesar_doc(ruta)
        elif ext == ".pdf":
            return self.pdf_service.procesar(ruta)
        return {"texto_completo": ""}

    def _procesar_docx(self, ruta: str) -> dict:
        doc = Document(ruta)
        parrafos = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
        texto_completo = "\n".join(parrafos)
        tablas = []
        for t in doc.tables:
            for row in t.rows:
                fila = [cell.text.strip() for cell in row.cells]
                linea = " | ".join(fila)
                if linea.strip():
                    parrafos.append(linea)
                    texto_completo += "\n" + linea
        return {"texto_completo": texto_completo, "parrafos": parrafos, "tablas": tablas}

    def _procesar_doc(self, ruta: str) -> dict:
        texto = self._extraer_con_word(ruta)
        if not texto:
            texto = self._extraer_con_olefile(ruta)
        parrafos = [p for p in texto.split("\n") if p.strip()]
        return {"texto_completo": texto, "parrafos": parrafos, "tablas": []}

    def _extraer_con_word(self, ruta: str) -> str:
        ps_script = f"""
$word = New-Object -ComObject Word.Application
$word.Visible = $false
try {{
    $doc = $word.Documents.Open('{ruta.replace("'", "''")}')
    $text = $doc.Content.Text
    $doc.Close()
    return $text
}} finally {{
    $word.Quit()
    [System.Runtime.Interopservices.Marshal]::ReleaseComObject($word)
}}
"""
        try:
            result = subprocess.run(
                ["powershell", "-NoProfile", "-Command", ps_script],
                capture_output=True, text=True, timeout=30, check=False
            )
            if result.returncode == 0 and result.stdout.strip():
                return result.stdout.strip()
        except Exception:
            pass
        return ""

    def _extraer_con_olefile(self, ruta: str) -> str:
        try:
            import olefile
            ole = olefile.OleFileIO(ruta)
            if ole.exists("WordDocument"):
                try:
                    stream = ole.openstream("WordDocument")
                    data = stream.read()
                    texto = data.decode("utf-16-le", errors="ignore")
                    texto = "".join(c for c in texto if c.isprintable() or c in "\n\r\t")
                    return texto.strip()
                except Exception:
                    pass
                try:
                    stream = ole.openstream("1Table")
                    data = stream.read()
                    texto = data.decode("utf-16-le", errors="ignore")
                    texto = "".join(c for c in texto if c.isprintable() or c in "\n\r\t")
                    if texto.strip():
                        return texto.strip()
                except Exception:
                    pass
            ole.close()
        except Exception:
            pass
        return ""
