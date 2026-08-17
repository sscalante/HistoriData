import { useState, useEffect, useCallback } from 'react';
import { getRelaciones } from '../api/client';
import { GitMerge, ArrowRight, RefreshCw } from 'lucide-react';

export default function RelacionesPage() {
  const [relaciones, setRelaciones] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const fetchRelaciones = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await getRelaciones({ per_page: 200 });
      setRelaciones(Array.isArray(data) ? data : []);
    } catch (err) {
      setError(err.response?.data?.detail || err.message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => { fetchRelaciones(); }, [fetchRelaciones]);

  const tipoColor = (tipo) => {
    const map = {
      persona: 'bg-blue-100 text-blue-700 border-blue-200',
      lugar: 'bg-green-100 text-green-700 border-green-200',
      institucion: 'bg-purple-100 text-purple-700 border-purple-200',
      evento: 'bg-orange-100 text-orange-700 border-orange-200',
      concepto: 'bg-yellow-100 text-yellow-700 border-yellow-200',
      fecha: 'bg-cyan-100 text-cyan-700 border-cyan-200',
      cargo: 'bg-pink-100 text-pink-700 border-pink-200',
    };
    return map[tipo] || 'bg-slate-100 text-slate-700 border-slate-200';
  };

  const relacionColor = (tipo) => {
    const map = {
      gobernante: 'bg-amber-100 text-amber-700',
      aliado: 'bg-emerald-100 text-emerald-700',
      enemigo: 'bg-red-100 text-red-700',
      coocurre: 'bg-slate-100 text-slate-600',
    };
    return map[tipo] || 'bg-slate-100 text-slate-600';
  };

  const agrupadas = {};
  relaciones.forEach((r) => {
    const key = `${r.tipo_a}|${r.tipo_b}|${r.tipo_relacion}`;
    if (!agrupadas[key]) {
      agrupadas[key] = { tipo_a: r.tipo_a, tipo_b: r.tipo_b, tipo_relacion: r.tipo_relacion, count: 0, peso_total: 0 };
    }
    agrupadas[key].count++;
    agrupadas[key].peso_total += r.peso || 1;
  });

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-lg font-semibold text-slate-800">Relaciones Extraídas</h2>
          <p className="text-sm text-slate-400">{relaciones.length} relaciones en total</p>
        </div>
        <button onClick={fetchRelaciones} disabled={loading} className="flex items-center gap-2 px-4 py-2 bg-amber-500 hover:bg-amber-600 text-white rounded-xl text-sm font-medium transition-colors disabled:opacity-50">
          <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
          Recargar
        </button>
      </div>

      {error && (
        <div className="p-3 rounded-xl bg-red-50 text-red-600 border border-red-200 text-sm">{error}</div>
      )}

      {relaciones.length === 0 ? (
        <div className="text-center py-16 bg-white rounded-xl border border-slate-200 text-slate-400">
          <GitMerge className="w-12 h-12 mx-auto mb-3 text-slate-300" />
          <p className="text-lg font-medium">No hay relaciones extraídas</p>
          <p className="text-sm mt-1">Procesa un texto en el pipeline para generar relaciones</p>
        </div>
      ) : (
        <>
          <div className="bg-white rounded-xl border border-slate-200 p-4">
            <h3 className="text-sm font-medium text-slate-500 mb-3">Resumen por tipo de relación</h3>
            <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-3">
              {Object.values(agrupadas).map((g, i) => (
                <div key={i} className="flex items-center gap-3 p-3 bg-slate-50 rounded-lg border border-slate-100">
                  <div className="flex items-center gap-1 text-xs">
                    <span className={`px-1.5 py-0.5 rounded font-medium ${tipoColor(g.tipo_a)}`}>{g.tipo_a}</span>
                    <ArrowRight className="w-3 h-3 text-slate-400" />
                    <span className={`px-1.5 py-0.5 rounded font-medium ${tipoColor(g.tipo_b)}`}>{g.tipo_b}</span>
                  </div>
                  <span className={`px-1.5 py-0.5 rounded text-xs font-medium ${relacionColor(g.tipo_relacion)}`}>{g.tipo_relacion}</span>
                  <span className="ml-auto text-sm font-bold text-slate-700">{g.count}</span>
                </div>
              ))}
            </div>
          </div>

          <div className="bg-white rounded-xl border border-slate-200 overflow-hidden">
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead className="bg-slate-50 border-b border-slate-200">
                  <tr>
                    <th className="px-4 py-3 text-left font-medium text-slate-500">Tipo A</th>
                    <th className="px-4 py-3 text-center font-medium text-slate-500">&rarr;</th>
                    <th className="px-4 py-3 text-left font-medium text-slate-500">Tipo B</th>
                    <th className="px-4 py-3 text-left font-medium text-slate-500">Relación</th>
                    <th className="px-4 py-3 text-right font-medium text-slate-500">Peso</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {relaciones.slice(0, 100).map((r, i) => (
                    <tr key={r.id || i} className="hover:bg-slate-50 transition-colors">
                      <td className="px-4 py-3">
                        <span className={`px-2 py-0.5 rounded-full text-xs font-medium ${tipoColor(r.tipo_a)}`}>{r.tipo_a}</span>
                      </td>
                      <td className="px-4 py-3 text-center">
                        <ArrowRight className="w-4 h-4 text-slate-400 mx-auto" />
                      </td>
                      <td className="px-4 py-3">
                        <span className={`px-2 py-0.5 rounded-full text-xs font-medium ${tipoColor(r.tipo_b)}`}>{r.tipo_b}</span>
                      </td>
                      <td className="px-4 py-3">
                        <span className={`px-2 py-0.5 rounded text-xs font-medium ${relacionColor(r.tipo_relacion)}`}>{r.tipo_relacion}</span>
                      </td>
                      <td className="px-4 py-3 text-right">
                        <span className="font-semibold text-slate-700">{r.peso}</span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            {relaciones.length > 100 && (
              <div className="px-4 py-2 bg-slate-50 text-xs text-slate-400 border-t border-slate-200">
                Mostrando 100 de {relaciones.length} relaciones
              </div>
            )}
          </div>
        </>
      )}
    </div>
  );
}
