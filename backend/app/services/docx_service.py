import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
from docx import Document


class DocxToJson:
    def convertir(self, ruta: str, clasificar: bool = True) -> dict:
        doc = Document(ruta)
        parrafos = []
        tablas = []
        for p in doc.paragraphs:
            if p.text.strip():
                parrafos.append({
                    "estilo": p.style.name if p.style else "",
                    "texto": p.text.strip(),
                })
        for t in doc.tables:
            filas = []
            for row in t.rows:
                filas.append([cell.text.strip() for cell in row.cells])
            tablas.append(filas)
        notas_pie = self._extraer_notas(ruta, "word/footnotes.xml", "nota_al_pie")
        notas_final = self._extraer_notas(ruta, "word/endnotes.xml", "nota_al_final")
        return {
            "parrafos": parrafos,
            "tablas": tablas,
            "notas_pie": notas_pie,
            "notas_final": notas_final,
        }

    def _extraer_notas(self, ruta, archivo_interno, tipo):
        NS = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
        notas = []
        try:
            with zipfile.ZipFile(ruta) as z:
                if archivo_interno not in z.namelist():
                    return []
                xml = ET.fromstring(z.read(archivo_interno))
                for note in xml.iter(f"{{{NS['w']}}}footnote" if tipo == "nota_al_pie" else f"{{{NS['w']}}}endnote"):
                    note_id = note.get(f"{{{NS['w']}}}id", "")
                    if note_id in ("-1", "0", ""):
                        continue
                    textos = []
                    for t in note.iter(f"{{{NS['w']}}}t"):
                        if t.text:
                            textos.append(t.text)
                    texto = "".join(textos).strip()
                    if texto:
                        notas.append({"tipo": tipo, "numero": len(notas) + 1, "texto": texto, "id_xml": note_id})
        except Exception:
            pass
        return notas
