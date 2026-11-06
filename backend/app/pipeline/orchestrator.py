import logging
from datetime import datetime
from pathlib import Path
from typing import Optional

from app.config import DATA_PATH

from app.db.session import get_session
from app.models import Documento
from app.nlp.engine import EngineNLP, engine as _engine_nlp
from app.nlp.learning.active_learner import ActiveLearner
from app.nlp.knowledge import kb
from app.nlp.relacion_extractor import relacion_extractor
from app.nlp.table_extractor import extraer_tablas, tabla_a_entidades
from app.services.doc_service import DocService

logger = logging.getLogger(__name__)


class PipelineOrchestrator:
    def __init__(self, engine_nlp: EngineNLP, active_learner: Optional[ActiveLearner] = None):
        self.engine = engine_nlp
        self.learner = active_learner or ActiveLearner()
        self.doc_service = DocService()

    def procesar_documento(self, documento_id: int) -> dict:
        import time
        session = next(get_session())
        t_inicio = time.time()
        try:
            doc = session.query(Documento).filter(Documento.id == documento_id).first()
            if not doc:
                return {"exito": False, "error": f"Documento {documento_id} no encontrado"}

            texto, metadatos = self._extraer_info(doc)
            self._actualizar_ficha_tecnica(doc, metadatos)
            if texto and not doc.contenido_texto:
                # Persistir el texto extraído para no depender del archivo
                doc.contenido_texto = texto
            if not texto.strip():
                if metadatos.get("requiere_ocr"):
                    doc.procesado = True
                    doc.fecha_procesamiento = datetime.now()
                    doc.tiempo_procesamiento_ms = int((time.time() - t_inicio) * 1000)
                    session.commit()
                    return {
                        "exito": True,
                        "documento_id": documento_id,
                        "entidades": [],
                        "resumen": {},
                        "requiere_ocr": True,
                        "pdf_type": metadatos.get("pdf_type"),
                    }
                return {"exito": False, "error": "Documento vacío"}

            # Segmentación: ubicar cada entidad en su folio/sección del texto
            segmentos = self._segmentar_texto(texto)

            entidades = self.engine.extraer(texto)

            # Extraer entidades estructuradas de tablas Markdown (si existen)
            if metadatos.get("markdown"):
                tablas = extraer_tablas(metadatos["markdown"])
                if tablas:
                    doc.tablas_json = json.dumps(tablas, ensure_ascii=False)
                    for ent in tabla_a_entidades(tablas):
                        ent.setdefault("estrategias", ["tabla"])
                        ent.setdefault("contexto", "tabla")
                        entidades.append(ent)
            self._asignar_segmentos(entidades, texto, segmentos)
            # Derivar rango de folios/archivísticos si el documento no los trae
            folios = [s["nombre"] for s in segmentos if s["nombre"] != "Inicio"]
            if folios:
                if not doc.folio_inicio:
                    doc.folio_inicio = folios[0]
                if not doc.folio_fin:
                    doc.folio_fin = folios[-1]
            resultado = self._persistir_entidades(session, documento_id, entidades)

            relaciones = relacion_extractor.extraer_relaciones(texto, entidades)
            self._persistir_relaciones(session, documento_id, relaciones)

            doc.procesado = True
            doc.fecha_procesamiento = datetime.now()
            doc.num_entidades = len(entidades)
            doc.tiempo_procesamiento_ms = int((time.time() - t_inicio) * 1000)
            session.commit()

            return {
                "exito": True,
                "documento_id": documento_id,
                "entidades": entidades,
                "relaciones": relaciones,
                "resumen": resultado,
                "requiere_ocr": bool(metadatos.get("requiere_ocr")),
                "ocr_aplicado": bool(metadatos.get("ocr_aplicado")),
                "pdf_type": metadatos.get("pdf_type"),
            }

        except Exception as e:
            session.rollback()
            logger.error(f"Error procesando documento {documento_id}: {e}", exc_info=True)
            return {"exito": False, "error": str(e)}
        finally:
            session.close()

    def procesar_texto_directo(self, texto: str, metadata: dict = None) -> dict:
        if not texto.strip():
            return {"exito": False, "error": "Texto vacío"}

        session = next(get_session())
        try:
            doc = Documento(
                nombre="[texto directo]",
                contenido_texto=texto,
                procesado=True,
                fecha_procesamiento=datetime.now(),
            )
            session.add(doc)
            session.flush()

            entidades = self.engine.extraer(texto)
            self._persistir_entidades(session, doc.id, entidades)

            relaciones = relacion_extractor.extraer_relaciones(texto, entidades)
            self._persistir_relaciones(session, doc.id, relaciones)

            session.commit()

            return {
                "exito": True,
                "documento_id": doc.id,
                "entidades": entidades,
                "relaciones": relaciones,
                "total": len(entidades),
                "metadata": metadata or {},
            }
        except Exception as e:
            session.rollback()
            logger.error("Error procesando texto directo: %s", e, exc_info=True)
            return {"exito": False, "error": str(e)}
        finally:
            session.close()

    def _extraer_texto(self, doc: Documento) -> str:
        texto, _ = self._extraer_info(doc)
        return texto

    def _extraer_info(self, doc: Documento) -> tuple[str, dict]:
        if doc.contenido_texto:
            return doc.contenido_texto, {}
        if doc.ruta_archivo:
            ruta = str(doc.ruta_archivo)
            if not Path(ruta).exists():
                # Recuperación de rutas rotas (p. ej. si el proyecto cambió de equipo):
                # buscar el archivo por nombre en la carpeta de uploads actual.
                candidata = DATA_PATH / "uploads" / Path(ruta).name
                if candidata.exists():
                    ruta = str(candidata)
                    doc.ruta_archivo = ruta
            ext = Path(ruta).suffix.lower()
            try:
                if ext in (".docx", ".doc", ".pdf", ".pptx", ".xlsx", ".html", ".htm", ".md"):
                    resultado = self.doc_service.procesar(ruta)
                    texto = resultado.get("texto_completo", "")
                    if resultado.get("markdown"):
                        doc.contenido_markdown = resultado["markdown"]
                    if texto or resultado.get("pdf_type"):
                        return texto, resultado
                elif ext == ".txt":
                    return self._leer_texto_plano(Path(ruta)), {}
                elif ext == ".json":
                    with open(ruta, "r", encoding="utf-8", errors="ignore") as f:
                        import json
                        data = json.load(f)
                        if isinstance(data, str):
                            return data, {}
                        if isinstance(data, dict):
                            return json.dumps(data, ensure_ascii=False), {}
                        return str(data), {}
            except Exception as e:
                logger.warning("Error extrayendo texto de %s: %s", ruta, e, exc_info=True)
        return doc.contenido_texto or "", {}

    @staticmethod
    def _leer_texto_plano(ruta: Path) -> str:
        """Lee texto plano con tolerancia de codificación (utf-8, latin-1)."""
        for enc in ("utf-8", "latin-1"):
            try:
                return Path(ruta).read_text(encoding=enc, errors="strict")
            except UnicodeDecodeError:
                continue
        return Path(ruta).read_text(encoding="utf-8", errors="ignore")

    def _actualizar_ficha_tecnica(self, doc: Documento, metadatos: dict):
        """Rellena los campos técnicos del documento tras la extracción."""
        import hashlib
        if doc.ruta_archivo and Path(doc.ruta_archivo).exists():
            ruta = Path(doc.ruta_archivo)
            try:
                doc.hash_sha256 = hashlib.sha256(ruta.read_bytes()).hexdigest()
                doc.tamano_bytes = ruta.stat().st_size
                doc.formato = ruta.suffix.lower().lstrip(".")
            except Exception:
                pass
        doc.requiere_ocr = bool(metadatos.get("requiere_ocr"))
        doc.ocr_aplicado = bool(metadatos.get("ocr_aplicado"))
        if metadatos.get("paginas"):
            doc.paginas = metadatos["paginas"]
        if metadatos.get("confianza") is not None:
            doc.confianza_extraccion = str(metadatos["confianza"])
        fmt = (doc.formato or "").lower()
        doc.metodo_extraccion = {
            "pdf": "pdf_inspector+ocr" if doc.ocr_aplicado else "pdf_inspector",
            "docx": "markitdown", "doc": "markitdown(word-com)" if doc.ocr_aplicado else "markitdown",
            "pptx": "markitdown", "xlsx": "markitdown", "html": "markitdown", "htm": "markitdown",
            "md": "markitdown", "txt": "texto_plano", "json": "json_directo",
        }.get(fmt, "texto_plano" if not doc.ruta_archivo else fmt)

    @staticmethod
    def _segmentar_texto(texto: str) -> list[dict]:
        """Divide el texto en segmentos folio/sección usando encabezados del markdown (FOLIO, #)."""
        import re
        segmentos = []
        pos_actual = 0
        nombre_actual = "Inicio"
        lineas = texto.splitlines(keepends=True)
        for linea in lineas:
            m = re.match(r"^\s*(?:#+\s*)?\*{0,2}\s*((?:FOLIO|FS\.?|Fº)\s+[A-Za-z0-9\.\-]{1,10})\s*[:\.]?", linea, re.IGNORECASE)
            if m:
                nombre_actual = m.group(1).strip()
            _inicio = pos_actual
            pos_actual += len(linea)
            segmentos.append({"nombre": nombre_actual, "inicio": _inicio, "fin": pos_actual})
        # También encabezados markdown genéricos
        if not any(re.search(r"FOLIO", s["nombre"], re.I) for s in segmentos):
            segmentos = []
            pos_actual = 0
            nombre_actual = "Inicio"
            for linea in lineas:
                m = re.match(r"^\s*#{1,6}\s+(.+)$", linea)
                if m:
                    nombre_actual = m.group(1).strip()
                seg = {"nombre": nombre_actual, "inicio": pos_actual, "fin": pos_actual + len(linea)}
                pos_actual += len(linea)
                segmentos.append(seg)
        return segmentos

    @staticmethod
    def _asignar_segmentos(entidades: list[dict], texto: str, segmentos: list[dict]):
        """Asigna a cada entidad el segmento (folio/sección) donde aparece."""
        if not segmentos:
            for ent in entidades:
                ent.setdefault("segmento", None)
            return
        texto_lower = texto.lower()
        for ent in entidades:
            txt = ent.get("texto") or ""
            pos = texto_lower.find(txt.lower()) if txt else -1
            if pos < 0:
                ctx = (ent.get("contexto") or "").strip()
                # probar con fragmento del contexto (el texto normalizado
                # puede diferir ligeramente del original)
                for frag in [ctx[:60], ctx.strip("… .")]:
                    if frag:
                        pos = texto_lower.find(frag.lower())
                        if pos >= 0:
                            break
            seg_nombre = None
            if pos >= 0:
                for seg in segmentos:
                    if seg["inicio"] <= pos < seg["fin"]:
                        seg_nombre = seg["nombre"]
                        break
                if seg_nombre is None and segmentos:
                    seg_nombre = segmentos[-1]["nombre"]
            ent["segmento"] = seg_nombre

    def _persistir_entidades(self, session, documento_id: int, entidades: list[dict]) -> dict:
        from app.models.entidad_extraida import EntidadExtraida
        import json

        contadores = {}
        for ent in entidades:
            tipo = ent.get("tipo", "").lower()
            texto = ent.get("texto", "")
            confianza = ent.get("confianza", 0.0)
            frecuencia_adicional = ent.get("frecuencia", 1)
            try:
                existente = session.query(EntidadExtraida).filter(
                    EntidadExtraida.texto == texto,
                    EntidadExtraida.tipo == tipo,
                    EntidadExtraida.documento_id == documento_id,
                ).first()

                if existente:
                    existente.frecuencia = (existente.frecuencia or 0) + frecuencia_adicional
                    if ent.get("segmento"):
                        existente.segmento = ent["segmento"]
                    if confianza > (existente.confianza or 0):
                        existente.confianza = confianza
                    if ent.get("contexto"):
                        existente.contexto = ent["contexto"]
                    if ent.get("normalizado"):
                        existente.normalizado = ent["normalizado"]
                    est_existentes = set()
                    if existente.estrategias:
                        try:
                            est_existentes = set(json.loads(existente.estrategias))
                        except Exception:
                            pass
                    nuevas = set(ent.get("estrategias", []))
                    if nuevas - est_existentes:
                        existente.estrategias = json.dumps(
                            list(est_existentes | nuevas), ensure_ascii=False
                        )
                else:
                    instance = EntidadExtraida(
                        documento_id=documento_id,
                        tipo=tipo,
                        texto=texto,
                        confianza=confianza,
                        contexto=ent.get("contexto", ""),
                        normalizado=ent.get("normalizado"),
                        frecuencia=frecuencia_adicional,
                        estrategias=json.dumps(ent.get("estrategias", []), ensure_ascii=False),
                        metadata_json=json.dumps(ent.get("metadata", {}), ensure_ascii=False),
                        segmento=ent.get("segmento"),
                    )
                    session.add(instance)
                contadores[tipo] = contadores.get(tipo, 0) + 1
            except Exception as e:
                logger.warning("Error persistiendo entidad '%s' (%s) en doc %d: %s",
                               texto, tipo, documento_id, e, exc_info=True)
                continue
        session.flush()
        return contadores

    def _persistir_relaciones(self, session, documento_id: int, relaciones: list[dict]):
        from app.models.entidad_extraida import EntidadExtraida
        from app.models.relacion import Relacion
        for rel in relaciones:
            ent_a = session.query(EntidadExtraida).filter(
                EntidadExtraida.documento_id == documento_id,
                EntidadExtraida.texto == rel["entidad_a"],
                EntidadExtraida.tipo == rel["tipo_a"],
            ).first()
            ent_b = session.query(EntidadExtraida).filter(
                EntidadExtraida.documento_id == documento_id,
                EntidadExtraida.texto == rel["entidad_b"],
                EntidadExtraida.tipo == rel["tipo_b"],
            ).first()
            id_a = ent_a.id if ent_a else 0
            id_b = ent_b.id if ent_b else 0
            existente = session.query(Relacion).filter(
                Relacion.tipo_a == rel["tipo_a"],
                Relacion.id_a == id_a,
                Relacion.tipo_b == rel["tipo_b"],
                Relacion.id_b == id_b,
                Relacion.tipo_relacion == rel["categoria"],
            ).first()
            if existente:
                existente.peso = (existente.peso or 1) + 1
            else:
                session.add(Relacion(
                    tipo_a=rel["tipo_a"],
                    id_a=id_a,
                    tipo_b=rel["tipo_b"],
                    id_b=id_b,
                    tipo_relacion=rel["categoria"],
                    peso=1,
                ))
        session.flush()

    def registrar_feedback(self, documento_id: int, texto: str, accion: str, entity: dict):
        self.learner.registrar_correccion(documento_id, texto, accion, entity)
        return {"exito": True}


pipeline = PipelineOrchestrator(_engine_nlp)
