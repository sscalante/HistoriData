import logging
from datetime import datetime
from pathlib import Path
from typing import Optional

from app.db.session import get_session
from app.models import Documento
from app.nlp.engine import EngineNLP, engine as _engine_nlp
from app.nlp.learning.active_learner import ActiveLearner
from app.nlp.knowledge import kb
from app.nlp.relacion_extractor import relacion_extractor
from app.services.doc_service import DocService

logger = logging.getLogger(__name__)


class PipelineOrchestrator:
    def __init__(self, engine_nlp: EngineNLP, active_learner: Optional[ActiveLearner] = None):
        self.engine = engine_nlp
        self.learner = active_learner or ActiveLearner()
        self.doc_service = DocService()

    def procesar_documento(self, documento_id: int) -> dict:
        session = next(get_session())
        try:
            doc = session.query(Documento).filter(Documento.id == documento_id).first()
            if not doc:
                return {"exito": False, "error": f"Documento {documento_id} no encontrado"}

            texto, metadatos = self._extraer_info(doc)
            if not texto.strip():
                if metadatos.get("requiere_ocr"):
                    return {
                        "exito": True,
                        "documento_id": documento_id,
                        "entidades": [],
                        "resumen": {},
                        "requiere_ocr": True,
                        "pdf_type": metadatos.get("pdf_type"),
                    }
                return {"exito": False, "error": "Documento vacío"}

            entidades = self.engine.extraer(texto)
            resultado = self._persistir_entidades(session, documento_id, entidades)

            relaciones = relacion_extractor.extraer_relaciones(texto, entidades)
            self._persistir_relaciones(session, documento_id, relaciones)

            doc.procesado = True
            doc.fecha_procesamiento = datetime.now()
            session.commit()

            return {
                "exito": True,
                "documento_id": documento_id,
                "entidades": entidades,
                "relaciones": relaciones,
                "resumen": resultado,
                "requiere_ocr": bool(metadatos.get("requiere_ocr")),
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
            ext = Path(ruta).suffix.lower()
            try:
                if ext in (".docx", ".doc", ".pdf"):
                    resultado = self.doc_service.procesar(ruta)
                    texto = resultado.get("texto_completo", "")
                    if texto or resultado.get("pdf_type"):
                        return texto, resultado
                elif ext == ".txt":
                    with open(ruta, "r", encoding="utf-8", errors="ignore") as f:
                        return f.read(), {}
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
        from app.models.relacion import Relacion
        for rel in relaciones:
            existente = session.query(Relacion).filter(
                Relacion.tipo_a == rel["tipo_a"],
                Relacion.id_a == 0,
                Relacion.tipo_b == rel["tipo_b"],
                Relacion.id_b == 0,
                Relacion.tipo_relacion == rel["categoria"],
            ).first()
            if existente:
                existente.peso = (existente.peso or 1) + 1
            else:
                session.add(Relacion(
                    tipo_a=rel["tipo_a"],
                    id_a=0,
                    tipo_b=rel["tipo_b"],
                    id_b=0,
                    tipo_relacion=rel["categoria"],
                    peso=1,
                ))
        session.flush()

    def registrar_feedback(self, documento_id: int, texto: str, accion: str, entity: dict):
        self.learner.registrar_correccion(documento_id, texto, accion, entity)
        return {"exito": True}


pipeline = PipelineOrchestrator(_engine_nlp)
