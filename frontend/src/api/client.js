import axios from 'axios';
import { supabase } from '../lib/supabase';

const API = axios.create({
  baseURL: '/api',
  timeout: 60000,
  headers: { 'Content-Type': 'application/json' },
});

// Interceptor para agregar token de Supabase a cada request
API.interceptors.request.use(async (config) => {
  const { data: { session } } = await supabase.auth.getSession();
  if (session?.access_token) {
    config.headers.Authorization = `Bearer ${session.access_token}`;
  }
  return config;
});

export function setAuthToken(token) {
  API.defaults.headers.common['Authorization'] = `Bearer ${token}`;
}

export async function getEntities(tipo, params = {}) {
  const { data } = await API.get(`/${tipo}/`, { params });
  return data;
}

export async function getEntity(tipo, id) {
  const { data } = await API.get(`/${tipo}/${id}`);
  return data;
}

export async function createEntity(tipo, payload) {
  const { data } = await API.post(`/${tipo}/`, payload);
  return data;
}

export async function updateEntity(tipo, id, payload) {
  const { data } = await API.put(`/${tipo}/${id}`, payload);
  return data;
}

export async function deleteEntity(tipo, id) {
  const { data } = await API.delete(`/${tipo}/${id}`);
  return data;
}

// HMR FIX FINAL v3 - no trailing slash on /upload
export async function uploadDocument(formData) {
  try {
    const { data } = await API.post('/upload', formData);
    return data;
  } catch (error) {
    // Manejo de errores de subida
    if (error.response) {
      // Error del servidor (413, 500, etc.)
      const errorMsg = error.response.data.detail || error.response.data.message || 'Error en la subida de archivo'
      throw new Error(errorMsg)
    } else if (error.request) {
      // Sin respuesta del servidor (posible problema de red/CORS)
      throw new Error('No se recibió respuesta del servidor. Verifique la conexión y el CORS.')
    } else {
      // Error en la configuración de la petición
      throw new Error('Error al procesar la subida: ' + error.message)
    }
  }
}

export async function processDocument(documentoId) {
  try {
    const { data } = await API.post(`/procesar/${documentoId}`);
    return data;
  } catch (error) {
    if (error.response) {
      const errorMsg = error.response.data.detail || error.response.data.message || 'Error al procesar el documento'
      throw new Error(errorMsg)
    } else if (error.request) {
      throw new Error('No se recibió respuesta del servidor al procesar el documento')
    } else {
      throw new Error('Error al procesar el documento: ' + error.message)
    }
  }
}

export async function processText(texto) {
  const { data } = await API.post('/procesar-texto/', { texto });
  return data;
}

export async function getAnalytics() {
  const { data } = await API.get('/analytics/resumen');
  return data;
}

export async function getTopEntities() {
  const { data } = await API.get('/analytics/top-entities');
  return data;
}

export async function submitFeedback(documentoId, payload) {
  const { data } = await API.post(`/feedback/${documentoId}`, payload);
  return data;
}

export async function getFeedbackStats() {
  const { data } = await API.get('/feedback/stats');
  return data;
}

export async function getLotes() {
  const { data } = await API.get('/lotes');
  return data;
}

export async function getExtractedEntities(params = {}) {
  const { data } = await API.get('/entidades-extraidas', { params });
  return data;
}

export async function getExtractedEntitiesAgrupadas(params = {}) {
  const { data } = await API.get('/entidades-extraidas/agrupadas', { params });
  return data;
}

export async function getExtractedStats() {
  const { data } = await API.get('/entidades-extraidas/stats');
  return data;
}

export async function deleteExtractedEntity(id) {
  const { data } = await API.delete(`/entidades-extraidas/${id}`);
  return data;
}

export async function createEntidadExtraida(payload) {
  const { data } = await API.post('/entidades-extraidas', payload);
  return data;
}

export async function promoteEntity(texto, tipo) {
  const { data } = await API.post('/entidades-extraidas/promover', null, { params: { texto, tipo } });
  return data;
}

export async function promoteEntitiesBatch(entidades) {
  const { data } = await API.post('/entidades-extraidas/promover-lote', { entidades });
  return data;
}

export async function getKBInfo() {
  const { data } = await API.get('/kb/info');
  return data;
}

export async function getKBModules() {
  const { data } = await API.get('/kb/modulos');
  return data;
}

export async function activateKBModule(nombre) {
  const { data } = await API.post(`/kb/modulos/${nombre}`);
  return data;
}

export async function reloadKB() {
  const { data } = await API.post('/kb/recargar');
  return data;
}

export async function getCooccurrence(tipo = 'personas', limit = 30) {
  const { data } = await API.get('/analytics/cooccurrence', { params: { tipo, limit } });
  return data;
}

export async function getMetricasIngestaOCR() {
  const { data } = await API.get('/analytics/metricas-ingesta-ocr');
  return data;
}

export async function getDistribucionHistoriografica() {
  const { data } = await API.get('/analytics/distribucion-historiografica');
  return data;
}

export async function getTopEntidadesCoocurrentes(tipo = 'personas', limite = 30) {
  const { data } = await API.get('/analytics/top-entidades-coocurrentes', { params: { tipo, limite } });
  return data;
}

export async function getDistribucionCampoHistoriografico() {
  const { data } = await API.get('/analytics/distribucion-campo-historiografico');
  return data;
}

export async function exportEntitiesCSV(params = {}) {
  const { data } = await API.get('/entidades-extraidas', { params: { ...params, per_page: 9999 } });
  return data;
}

export async function getTimeline() {
  const { data } = await API.get('/analytics/timeline');
  return data;
}

export async function getProyectos() {
  const { data } = await API.get('/proyectos/');
  return data;
}

export async function createProyecto(payload) {
  const { data } = await API.post('/proyectos/', payload);
  return data;
}

export async function getProyecto(id) {
  const { data } = await API.get(`/proyectos/${id}`);
  return data;
}

export async function deleteProyecto(id) {
  const { data } = await API.delete(`/proyectos/${id}`);
  return data;
}

export async function asignarDocumentoAProyecto(proyectoId, documentoId) {
  const { data } = await API.post(`/proyectos/${proyectoId}/asignar-documento/${documentoId}`);
  return data;
}

export async function getRelaciones(params = {}) {
  const { data } = await API.get('/relaciones/', { params });
  return data;
}

export async function createRelacion(payload) {
  const { data } = await API.post('/relaciones/', payload);
  return data;
}

export async function deleteRelacion(id) {
  const { data } = await API.delete(`/relaciones/${id}`);
  return data;
}

export async function getNotas(params = {}) {
  const { data } = await API.get('/notas/', { params });
  return data;
}

export async function createNota(payload) {
  const { data } = await API.post('/notas/', payload);
  return data;
}

export async function deleteNota(id) {
  const { data } = await API.delete(`/notas/${id}`);
  return data;
}

export async function getDocumentos(params = {}) {
  const { data } = await API.get('/documentos/', { params });
  return data;
}

export async function createDocumento(payload) {
  const { data } = await API.post('/documentos/', payload);
  return data;
}

export async function deleteDocumento(id) {
  const { data } = await API.delete(`/documentos/${id}`);
  return data;
}

async function downloadFile(url, params, filename, formato) {
  const isJson = formato === 'json';
  const res = await API.get(url, { params, responseType: isJson ? 'json' : 'blob' });
  let blob;
  if (isJson) {
    blob = new Blob([JSON.stringify(res.data, null, 2)], { type: 'application/json' });
  } else {
    const tipos = {
      csv: 'text/csv;charset=utf-8',
      cypher: 'text/plain;charset=utf-8',
    };
    blob = new Blob([res.data], { type: tipos[formato] || 'text/plain;charset=utf-8' });
  }
  const link = document.createElement('a');
  link.href = URL.createObjectURL(blob);
  link.download = filename;
  link.click();
  URL.revokeObjectURL(link.href);
}

export function exportDocumento(documentoId, formato = 'json') {
  return downloadFile(`/export/documento/${documentoId}`, { formato },
    `documento_${documentoId}.${formato}`, formato);
}

export function exportProyecto(proyectoId) {
  return downloadFile(`/export/proyecto/${proyectoId}`, {},
    `proyecto_${proyectoId}.json`, 'json');
}

export function exportDocumentoNeo4j(documentoId) {
  return downloadFile(`/export/neo4j/documento/${documentoId}`, {},
    `documento_${documentoId}.cypher`, 'cypher');
}

export default API;
// TRIGGER_HMR
