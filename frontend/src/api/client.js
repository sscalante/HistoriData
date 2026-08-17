import axios from 'axios';

const API = axios.create({
  baseURL: '/api',
  timeout: 60000,
  headers: { 'Content-Type': 'application/json' },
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

export async function uploadDocument(formData) {
  const { data } = await API.post('/upload/', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });
  return data;
}

export async function processDocument(documentoId) {
  const { data } = await API.post(`/procesar/${documentoId}`);
  return data;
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

export async function promoteEntity(texto, tipo) {
  const { data } = await API.post('/entidades-extraidas/promover', null, { params: { texto, tipo } });
  return data;
}

export async function promoteEntitiesBatch(entidades) {
  const { data } = await API.post('/entidades-extraidas/promover-lote', { entidades });
  return data;
}

export default API;
