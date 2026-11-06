"""Capa de servicios de consultas analíticas sobre la base de datos HistoriData.

Proporciona métodos optimizados usando SQLAlchemy para obtener métricas de
ingesta, distribución historiográfica y top entidades co-ocurrentes.
"""

from collections import defaultdict
from typing import List, Dict, Optional, Any

from sqlalchemy.orm import Session
from sqlalchemy import func, text, desc, and_, or_

from app.models.documento import Documento


class AnalyticsService:
    """Servicios de análisis sobre la base de datos HistoriData."""
    
    def __init__(self, session: Session):
        self.session = session
    
    # ============================================================
    # Métricas de ingesta y calidad de OCR
    # ============================================================
    
    def metricas_ingesta_ocr(self, 
                            fuente_primaria_id: Optional[int] = None) -> Dict[str, Any]:
        """Métricas de ingesta y calidad de OCR agrupadas por fuente_primaria_id."""
        
        # Query base
        base_q = self.session.query(Documento)
        
        if fuente_primaria_id:
            base_q = base_q.filter(Documento.fuente_primaria_id == fuente_primaria_id)
        
        # Contadores separados para evitar issues con func.case() anidados
        total = base_q.count()
        con_ocr = base_q.filter(Documento.requiere_ocr == True).count()
        ocr_aplicado = base_q.filter(Documento.ocr_aplicado == True).count()
        procesados = base_q.filter(Documento.procesado == True).count()
        
        # Promedio y suma de tamaños
        tamano_promedio = base_q.with_entities(func.avg(Documento.tamano_bytes)).scalar()
        tamano_total = base_q.with_entities(func.sum(Documento.tamano_bytes)).scalar()
        
        return {
            "total_documentos": total or 0,
            "documentos_con_ocr_requerido": con_ocr or 0,
            "documentos_con_ocr_aplicado": ocr_aplicado or 0,
            "porcentaje_con_ocr": round(((con_ocr or 0) / total * 100) if total else 0, 2),
            "porcentaje_ocr_aplicado": round(((ocr_aplicado or 0) / total * 100) if total else 0, 2),
            "porcentaje_procesados": round(((procesados or 0) / total * 100) if total else 0, 2),
            "tamano_promedio_bytes": round(float(tamano_promedio) if tamano_promedio else 0, 2),
            "tamano_total_bytes": int(tamano_total) if tamano_total else 0,
        }
    
    # ============================================================
    # Distribución historiográfica
    # ============================================================
    
    def distribucion_historiografica(self,
                                     fuente_primaria_id: Optional[int] = None,
                                     año_inicio: Optional[int] = None,
                                     año_fin: Optional[int] = None) -> Dict[str, Any]:
        """Distribución historiográfica por fondo, serie, año y lugar de expedición."""
        
        # Distribución por fondo y serie
        query = self.session.query(
            Documento.fondo,
            Documento.serie,
            func.count(Documento.id).label("total_documentos")
        ).group_by(Documento.fondo, Documento.serie)
        
        if fuente_primaria_id:
            query = query.filter(Documento.fuente_primaria_id == fuente_primaria_id)
        
        if año_inicio:
            query = query.filter(text("CAST(fecha_documento AS INTEGER) >= :ai")).params(ai=año_inicio)
        if año_fin:
            query = query.filter(text("CAST(fecha_documento AS INTEGER) <= :af")).params(af=año_fin)
        
        rows = query.all()
        
        distribucion = []
        for row in rows:
            distribucion.append({
                "fondo": row.fondo,
                "serie": row.serie,
                "total_documentos": row.total_documentos,
            })
        
        # Distribución por año
        # Usamos with_entities en lugar de text().label() para evitar problemas de mapper
        anios_query = self.session.query(
            Documento.fecha_documento,
            func.count(Documento.id).label("cantidad")
        ).filter(
            Documento.fecha_documento.isnot(None)
        ).group_by(Documento.fecha_documento)
        
        if año_inicio:
            # Filtrar por año usando comparación de string (formato YYYY)
            anios_query = anios_query.filter(
                Documento.fecha_documento >= str(año_inicio)
            )
        if año_fin:
            anios_query = anios_query.filter(
                Documento.fecha_documento <= str(año_fin)
            )
        
        if fuente_primaria_id:
            anios_query = anios_query.filter(Documento.fuente_primaria_id == fuente_primaria_id)
        
        anios_distribucion = anios_query.all()
        
        # Formatear los años - extraer el número del string
        años_formateados = []
        for fecha, cantidad in anios_distribucion:
            if fecha:
                # Extraer el año del string (puede tener formato "2023-01-01" o solo "2023")
                año_str = str(fecha)[:4]
                try:
                    año = int(año_str)
                    if 1000 <= año <= 2100:
                        años_formateados.append({"anio": año, "cantidad": cantidad})
                except ValueError:
                    pass
        
        return {
            "por_fondo_serie": distribucion,
            "por_anio": [{"anio": int(r.anio), "cantidad": r.cantidad} for r in anios_distribucion if r.anio],
        }
    
    # ============================================================
    # Top entidades co-ocurrente por fuente primaria
    # ============================================================
    
    def top_entidades_coocurrentes(self,
                                  fuente_primaria_id: Optional[int] = None,
                                  limite: int = 30,
                                  tipo: Optional[str] = None) -> Dict[str, Any]:
        """Top de entidades co-ocurrentes por fuente primaria."""
        
        from collections import defaultdict
        
        from app.models.entidad_extraida import EntidadExtraida
        
        # Query base de entidades extraídas con documento_id
        query = self.session.query(
            EntidadExtraida.documento_id,
            EntidadExtraida.tipo,
            EntidadExtraida.texto
        ).filter(EntidadExtraida.documento_id.isnot(None))
        
        if tipo:
            query = query.filter(EntidadExtraida.tipo == tipo)
        
        if fuente_primaria_id:
            query = query.join(Documento, EntidadExtraida.documento_id == Documento.id)
            query = query.filter(Documento.fuente_primaria_id == fuente_primaria_id)
        
        entidades = query.all()
        
        # Agrupar por documento
        doc_entidades = defaultdict(set)
        
        for e in entidades:
            clave = f"{e.tipo}:{e.texto.lower().strip()}"
            doc_entidades[e.documento_id].add(clave)
        
        # Calcular co-ocurrencias
        cooc = defaultdict(int)
        doc_ids = list(doc_entidades.keys())
        
        for i in range(len(doc_ids)):
            for j in range(i + 1, len(doc_ids)):
                doc_id1 = doc_ids[i]
                doc_id2 = doc_ids[j]
                comunes = doc_entidades[doc_id1] & doc_entidades[doc_id2]
                if comunes:
                    key = tuple(sorted([doc_id1, doc_id2]))
                    cooc[key] += len(comunes)
        
        # Ordenar y limitar
        top_cooc = sorted(cooc.items(), key=lambda x: x[1], reverse=True)[:limite]
        
        # Construir resultado
        entidad_pesos = defaultdict(int)
        enlaces = []
        all_entity_names = set()
        
        for (doc_id1, doc_id2), peso in top_cooc:
            ents1 = self.session.query(EntidadExtraida.texto, EntidadExtraida.tipo)\
                .filter(EntidadExtraida.documento_id == doc_id1)\
                .limit(3).all()
            ents2 = self.session.query(EntidadExtraida.texto, EntidadExtraida.tipo)\
                .filter(EntidadExtraida.documento_id == doc_id2)\
                .limit(3).all()
            
            for texto, tipo in ents1:
                nombre = f"{tipo}:{texto}" if texto else "desconocido"
                entidad_pesos[nombre] += 1
                all_entity_names.add(nombre)
            
            for texto, tipo in ents2:
                nombre = f"{tipo}:{texto}" if texto else "desconocido"
                entidad_pesos[nombre] += 1
                all_entity_names.add(nombre)
            
            enlaces.append({
                "source": doc_id1,
                "target": doc_id2,
                "weight": peso,
            })
        
        nodos = [
            {"id": idx, "name": nombre, "group": entidad_pesos[nombre] % 10 + 1}
            for idx, nombre in enumerate(sorted(all_entity_names))
        ]
        
        return {
            "nodos": nodos,
            "enlaces": enlaces,
            "total_nodos_unicos": len(all_entity_names),
            "total_enlaces": len(enlaces),
        }
    
    # ============================================================
    # Top entidades por frecuencia y fuente
    # ============================================================
    
    def top_entidades_por_fuente(self,
                                 limite: int = 20,
                                 tipo: Optional[str] = None,
                                 fuente_primaria_id: Optional[int] = None) -> List[Dict[str, Any]]:
        """Top de entidades extraídas agrupadas por frecuencia."""
        
        from app.models.entidad_extraida import EntidadExtraida
        
        query = self.session.query(
            EntidadExtraida.tipo,
            EntidadExtraida.texto,
            func.count(EntidadExtraida.id).label("frecuencia")
        )
        
        if fuente_primaria_id:
            query = query.join(Documento, EntidadExtraida.documento_id == Documento.id)
            query = query.filter(Documento.fuente_primaria_id == fuente_primaria_id)
        
        if tipo:
            query = query.filter(EntidadExtraida.tipo == tipo)
        
        rows = query.group_by(EntidadExtraida.tipo, EntidadExtraida.texto)\
                    .order_by(desc("frecuencia"))\
                    .limit(limite).all()
        
        return [
            {
                "tipo": r.tipo,
                "nombre": r.texto,
                "frecuencia": r.frecuencia,
            } for r in rows
        ]
    
    # ============================================================
    # Distribución por campo historiográfico
    # ============================================================
    
    def distribucion_campo_historiografico(self,
                                          fuente_primaria_id: Optional[int] = None) -> Dict[str, Any]:
        """Distribución de documentos por campos historiográficos clave."""
        
        # Documentos por fondo
        fondo_query = self.session.query(
            Documento.fondo,
            func.count(Documento.id).label("total")
        ).filter(Documento.fondo.isnot(None))
        
        if fuente_primaria_id:
            fondo_query = fondo_query.filter(Documento.fuente_primaria_id == fuente_primaria_id)
        
        fondo_rows = fondo_query.all()
        por_fondo = {row.fondo: row.total for row in fondo_rows if row.fondo}
        
        # Documentos por serie
        serie_query = self.session.query(
            Documento.serie,
            func.count(Documento.id).label("total")
        ).filter(Documento.serie.isnot(None))
        
        if fuente_primaria_id:
            serie_query = serie_query.filter(Documento.fuente_primaria_id == fuente_primaria_id)
        
        serie_rows = serie_query.all()
        por_serie = {row.serie: row.total for row in serie_rows if row.serie}
        
        # Documentos por tipo documentario
        tipo_query = self.session.query(
            Documento.tipo_documental,
            func.count(Documento.id).label("total")
        ).filter(Documento.tipo_documental.isnot(None))
        
        if fuente_primaria_id:
            tipo_query = tipo_query.filter(Documento.fuente_primaria_id == fuente_primaria_id)
        
        tipo_rows = tipo_query.all()
        por_tipo = {row.tipo_documental: row.total for row in tipo_rows if row.tipo_documental}
        
        # Documentos por lugar de expedición
        lugar_query = self.session.query(
            Documento.lugar_expedicion,
            func.count(Documento.id).label("total")
        ).filter(Documento.lugar_expedicion.isnot(None))
        
        if fuente_primaria_id:
            lugar_query = lugar_query.filter(Documento.fuente_primaria_id == fuente_primaria_id)
        
        lugar_rows = lugar_query.all()
        por_lugar = {row.lugar_expedicion: row.total for row in lugar_rows if row.lugar_expedicion}
        
        return {
            "por_fondo": dict(sorted(por_fondo.items(), key=lambda x: x[1], reverse=True)[:10]),
            "por_serie": dict(sorted(por_serie.items(), key=lambda x: x[1], reverse=True)[:10]),
            "por_tipo_documental": dict(sorted(por_tipo.items(), key=lambda x: x[1], reverse=True)[:10]),
            "por_lugar_expedicion": dict(sorted(por_lugar.items(), key=lambda x: x[1], reverse=True)[:10]),
        }