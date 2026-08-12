import { useState, useEffect } from 'react';
import { getFeedbackStats, getEntities } from '../api/client';
import FeedbackPanel from '../components/FeedbackPanel';
import { submitFeedback } from '../api/client';
import { MessageSquare, RefreshCw } from 'lucide-react';

export default function FeedbackPage() {
  const [stats, setStats] = useState(null);
  const [entities, setEntities] = useState([]);
  const [currentIdx, setCurrentIdx] = useState(0);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    getFeedbackStats().then(setStats).catch(() => {});
  }, []);

  const loadEntities = async () => {
    setLoading(true);
    try {
      const data = await getEntities('persona', { limit: 100 });
      const items = Array.isArray(data) ? data : data?.items || [];
      const filtered = items.filter((e) => e.confianza < 0.9 && e.confianza > 0.2).slice(0, 20);
      setEntities(filtered.length ? filtered : items.slice(0, 20));
      setCurrentIdx(0);
    } catch { }
    finally { setLoading(false); }
  };

  const handleFeedback = async (docId, accion, entity) => {
    try {
      await submitFeedback(docId, { texto: entity.texto, accion, entity });
      setCurrentIdx((prev) => prev + 1);
      const newStats = await getFeedbackStats();
      setStats(newStats);
    } catch { }
  };

  const current = entities[currentIdx];

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h3 className="font-semibold text-slate-800">Corrección de entidades</h3>
          <p className="text-sm text-slate-500">Ayuda a mejorar el modelo confirmando o corrigiendo entidades</p>
        </div>
        <button onClick={loadEntities} disabled={loading} className="flex items-center gap-2 px-4 py-2 bg-amber-500 hover:bg-amber-600 disabled:bg-amber-300 text-white rounded-xl text-sm font-medium transition-colors">
          <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
          Cargar pendientes
        </button>
      </div>

      {stats && (
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          {Object.entries(stats).map(([tipo, s]) => (
            <div key={tipo} className="bg-white rounded-xl border border-slate-200 p-4">
              <p className="text-sm font-medium capitalize text-slate-700">{tipo}</p>
              <div className="mt-2 flex gap-3 text-xs">
                <span className="text-green-600">✓ {s.confirmados || 0}</span>
                <span className="text-amber-600">✎ {s.corregidos || 0}</span>
                <span className="text-red-600">✗ {s.eliminados || 0}</span>
              </div>
            </div>
          ))}
        </div>
      )}

      {current ? (
        <div className="bg-white rounded-xl border border-slate-200 p-6">
          <div className="text-xs text-slate-400 mb-3">
            Entidad {currentIdx + 1} de {entities.length}
          </div>
          <FeedbackPanel entity={current} documentoId={current.documento_id || 1} onSubmit={handleFeedback} />
        </div>
      ) : (
        <div className="text-center py-12 bg-white rounded-xl border border-slate-200">
          <MessageSquare className="w-8 h-8 mx-auto mb-2 text-slate-300" />
          <p className="text-slate-400">No hay entidades pendientes de revisión</p>
          <p className="text-xs text-slate-300 mt-1">Carga entidades de baja confianza para corregir</p>
        </div>
      )}
    </div>
  );
}
