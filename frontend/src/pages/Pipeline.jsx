import { useState } from 'react';
import { processText } from '../api/client';
import EntityTable from '../components/EntityTable';
import FeedbackPanel from '../components/FeedbackPanel';
import { submitFeedback } from '../api/client';
import { Loader2, Play, FileText } from 'lucide-react';

export default function PipelinePage() {
  const [texto, setTexto] = useState('');
  const [entities, setEntities] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [selectedEntity, setSelectedEntity] = useState(null);
  const [documentoId, setDocumentoId] = useState(null);

  const handleProcess = async () => {
    if (!texto.trim()) return;
    setLoading(true);
    setError(null);
    setEntities([]);
    setDocumentoId(null);
    try {
      const res = await processText(texto);
      setEntities(res.entidades || []);
      setDocumentoId(res.documento_id || null);
    } catch (err) {
      setError(err.response?.data?.detail || err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleFeedback = async (docId, accion, entity) => {
    try {
      await submitFeedback(documentoId, { texto: entity.texto, accion, entity });
    } catch (err) {
      console.error(err);
    }
  };

  const handleSelect = (e) => setSelectedEntity(e);
  const handleDelete = (idx) => setEntities((prev) => prev.filter((_, i) => i !== idx));

  return (
    <div className="space-y-6">
      <div className="bg-white rounded-xl border border-slate-200 p-6">
        <h3 className="font-semibold text-slate-800 mb-3">Análisis directo de texto</h3>
        <textarea
          value={texto}
          onChange={(e) => setTexto(e.target.value)}
          placeholder="Pega aquí el texto de tu fuente primaria..."
          rows={8}
          className="w-full px-4 py-3 border border-slate-200 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-amber-400 resize-y font-mono"
        />
        <div className="flex items-center justify-between mt-3">
          <p className="text-xs text-slate-400">{texto.length} caracteres</p>
          <button onClick={handleProcess} disabled={loading || !texto.trim()} className="flex items-center gap-2 px-4 py-2 bg-amber-500 hover:bg-amber-600 disabled:bg-amber-300 text-white rounded-xl text-sm font-medium transition-colors">
            {loading ? <Loader2 className="w-4 h-4 animate-spin" /> : <Play className="w-4 h-4" />}
            {loading ? 'Procesando...' : 'Extraer Entidades'}
          </button>
        </div>
        {error && <p className="mt-2 text-sm text-red-500">{error}</p>}
      </div>

      {entities.length > 0 && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="lg:col-span-2">
            <EntityTable entities={entities} onDelete={handleDelete} onSelect={handleSelect} />
          </div>
          <div className="space-y-4">
            <FeedbackPanel entity={selectedEntity} documentoId={documentoId} onSubmit={handleFeedback} />
            {selectedEntity && (
              <div className="bg-white rounded-xl border border-slate-200 p-4">
                <h4 className="font-medium text-sm text-slate-800 mb-2">Detalle</h4>
                <div className="text-xs text-slate-600 space-y-1">
                  <p>Texto: <span className="font-mono">{selectedEntity.texto}</span></p>
                  <p>Tipo: {selectedEntity.tipo}</p>
                  <p>Confianza: {(selectedEntity.confianza * 100).toFixed(1)}%</p>
                  <p>Contexto: <span className="text-slate-400">{selectedEntity.contexto?.slice(0, 100)}...</span></p>
                </div>
              </div>
            )}
          </div>
        </div>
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
