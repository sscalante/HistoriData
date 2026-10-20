import { useState } from 'react';
import { processText } from '../api/client';
import EntityTable from '../components/EntityTable';
import FeedbackPanel from '../components/FeedbackPanel';
import { submitFeedback } from '../api/client';
import { Loader2, Play, FileText, AlertCircle, CheckCircle, Zap } from 'lucide-react';

export default function PipelinePage() {
  const [texto, setTexto] = useState('');
  const [entities, setEntities] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [selectedEntity, setSelectedEntity] = useState(null);
  const [documentoId, setDocumentoId] = useState(null);
  const [stats, setStats] = useState(null);

  const handleProcess = async () => {
    if (!texto.trim()) return;
    setLoading(true);
    setError(null);
    setEntities([]);
    setDocumentoId(null);
    setStats(null);
    try {
      const res = await processText(texto);
      setEntities(res.entidades || []);
      setDocumentoId(res.documento_id || null);
      setStats({
        total: res.total || (res.entidades || []).length,
        relaciones: (res.relaciones || []).length,
      });
    } catch (err) {
      setError(err.response?.data?.detail || err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleFeedback = async (docId, accion, entity) => {
    try {
      await submitFeedback(documentoId, { texto: entity.texto, accion, entity });
      setEntities(prev => prev.map(e => 
        e.texto === entity.texto && e.tipo === entity.tipo 
          ? { ...e, feedback: accion, confianza: accion === 'confirmar' ? 1.0 : e.confianza }
          : e
      ));
    } catch (err) {
      console.error(err);
      setError('Error al enviar feedback: ' + (err.response?.data?.detail || err.message));
    }
  };

  const handleSelect = (e) => setSelectedEntity(e);
  const handleDelete = (idx) => setEntities((prev) => prev.filter((_, i) => i !== idx));

  const getTipoCount = (tipo) => entities.filter(e => e.tipo === tipo).length;

  return (
    <div className="space-y-6">
      <div className="bg-white rounded-xl border border-slate-200 p-6">
        <h3 className="font-semibold text-slate-800 mb-3 flex items-center gap-2">
          <Zap className="w-5 h-5 text-amber-500" />
          Análisis directo de texto
        </h3>
        <p className="text-sm text-slate-500 mb-4">Pega un fragmento de texto histórico para extraer entidades con el motor NLP híbrido.</p>
        <textarea
          value={texto}
          onChange={(e) => setTexto(e.target.value)}
          placeholder="Ej: Simón Bolívar escribió a Santander desde Bogotá el 15 de agosto de 1819..."
          rows={8}
          className="w-full px-4 py-3 border border-slate-200 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-amber-400 resize-y font-mono"
        />
        <div className="flex flex-wrap items-center justify-between gap-3 mt-3">
          <p className="text-xs text-slate-400">{texto.length} caracteres</p>
          <button onClick={handleProcess} disabled={loading || !texto.trim()} className="flex items-center gap-2 px-4 py-2 bg-amber-500 hover:bg-amber-600 disabled:bg-amber-300 text-white rounded-xl text-sm font-medium transition-colors">
            {loading ? <Loader2 className="w-4 h-4 animate-spin" /> : <Play className="w-4 h-4" />}
            {loading ? 'Procesando...' : 'Extraer Entidades'}
          </button>
        </div>
        {error && (
          <div className="mt-3 p-3 bg-red-50 text-red-600 rounded-xl border border-red-200 flex items-center gap-2">
            <AlertCircle className="w-4 h-4" /> {error}
          </div>
        )}
      </div>

      {entities.length > 0 && (
        <>
          <div className="bg-white rounded-xl border border-slate-200 p-4">
            <div className="flex flex-wrap items-center justify-between gap-4">
              <div className="flex items-center gap-4">
                <div className="flex items-center gap-2 p-2 bg-green-50 rounded-lg">
                  <CheckCircle className="w-4 h-4 text-green-600" />
                  <span className="font-medium text-green-700">{entities.length} entidades extraídas</span>
                </div>
                {stats && (
                  <div className="flex items-center gap-4 text-sm text-slate-500">
                    <span><strong>{stats.total}</strong> total</span>
                    <span><strong>{stats.relaciones}</strong> relaciones</span>
                  </div>
                )}
              </div>
              <div className="flex flex-wrap gap-2">
                {['persona', 'lugar', 'institucion', 'evento', 'fecha', 'cargo', 'concepto'].map(t => {
                  const count = getTipoCount(t);
                  return count > 0 ? (
                    <span key={t} className="px-2 py-1 bg-slate-100 rounded-lg text-xs text-slate-600">
                      {t}: {count}
                    </span>
                  ) : null;
                })}
              </div>
            </div>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <div className="lg:col-span-2">
              <EntityTable entities={entities} onDelete={handleDelete} onSelect={handleSelect} />
            </div>
            <div className="space-y-4">
              <FeedbackPanel entity={selectedEntity} documentoId={documentoId} onSubmit={handleFeedback} />
              {selectedEntity && (
                <div className="bg-white rounded-xl border border-slate-200 p-4">
                  <h4 className="font-medium text-sm text-slate-800 mb-2">Detalle de entidad</h4>
                  <div className="text-xs text-slate-600 space-y-1">
                    <p>Texto: <span className="font-mono">{selectedEntity.texto}</span></p>
                    <p>Tipo: <span className="font-medium capitalize">{selectedEntity.tipo}</span></p>
                    <p>Confianza: {(selectedEntity.confianza * 100).toFixed(1)}%</p>
                    <p>Contexto: <span className="text-slate-400">{selectedEntity.contexto?.slice(0, 120)}...</span></p>
                    {selectedEntity.estrategias && (
                      <p>Estrategias: {selectedEntity.estrategias.map(s => s.replace('Estrategia', '')).join(', ')}</p>
                    )}
                    {selectedEntity.feedback && (
                      <p className="text-green-600">✓ Feedback: {selectedEntity.feedback}</p>
                    )}
                  </div>
                </div>
              )}
            </div>
          </div>
        </>
      )}

      {!entities.length && !loading && texto && (
        <div className="text-center py-12 text-slate-400 bg-white rounded-xl border border-slate-200">
          <FileText className="w-8 h-8 mx-auto mb-2 opacity-50" />
          <p>Presiona "Extraer Entidades" para comenzar</p>
        </div>
      )}
    </div>
  );
}
