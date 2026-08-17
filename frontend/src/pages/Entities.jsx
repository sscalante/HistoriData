import { useState, useEffect, useCallback } from 'react';
import { useSearchParams } from 'react-router-dom';
import { getExtractedEntitiesAgrupadas, getExtractedStats, promoteEntity } from '../api/client';
import { Database, Filter, Upload, CheckCircle, XCircle, BarChart3, FileText, Download } from 'lucide-react';

export default function EntitiesPage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const [tipo, setTipo] = useState(searchParams.get('tipo') || '');
  const [search, setSearch] = useState(searchParams.get('search') || '');
  const [entities, setEntities] = useState([]);
  const [stats, setStats] = useState({ total_ocurrencias: 0, entidades_unicas: 0, documentos: 0 });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [page, setPage] = useState(1);
  const [tiposStats, setTiposStats] = useState([]);
  const [promoting, setPromoting] = useState(null);
  const [promoteMsg, setPromoteMsg] = useState(null);

  const fetchTipos = useCallback(async () => {
    try {
      const data = await getExtractedStats();
      setTiposStats(Array.isArray(data) ? data : []);
    } catch {
      setTiposStats([]);
    }
  }, []);

  const fetchEntities = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const params = { page, per_page: 50 };
      if (tipo) params.tipo = tipo;
      if (search) params.search = search;
      const data = await getExtractedEntitiesAgrupadas(params);
      setEntities(Array.isArray(data.items) ? data.items : []);
      setStats(data.stats || { total_ocurrencias: 0, entidades_unicas: 0, documentos: 0 });
    } catch (err) {
      setError(err.response?.data?.detail || err.message);
      setEntities([]);
    } finally {
      setLoading(false);
    }
  }, [tipo, page, search]);

  useEffect(() => { fetchTipos(); }, []);
  useEffect(() => { fetchEntities(); }, [fetchEntities]);

  const handlePromote = async (entidad) => {
    if (!entidad?.texto || !entidad?.tipo) return;
    setPromoting(entidad.texto + entidad.tipo);
    setPromoteMsg(null);
    try {
      const res = await promoteEntity(entidad.texto, entidad.tipo);
      if (res.promovido) {
        setPromoteMsg({ tipo: 'success', texto: `"${entidad.texto}" promovido a ${entidad.tipo}` });
      } else {
        setPromoteMsg({ tipo: 'info', texto: `"${entidad.texto}" ya existía en ${entidad.tipo}` });
      }
    } catch (err) {
      setPromoteMsg({ tipo: 'error', texto: err.response?.data?.detail || err.message });
    } finally {
      setPromoting(null);
    }
  };

  const totalPages = Math.ceil(stats.entidades_unicas / 50);

  const badgeColor = (tipo) => {
    const map = { persona: 'bg-blue-100 text-blue-700', lugar: 'bg-green-100 text-green-700', institucion: 'bg-purple-100 text-purple-700', evento: 'bg-orange-100 text-orange-700', fecha: 'bg-cyan-100 text-cyan-700', cargo: 'bg-pink-100 text-pink-700', concepto: 'bg-yellow-100 text-yellow-700' };
    return map[tipo] || 'bg-slate-100 text-slate-700';
  };

  return (
    <div className="space-y-6">
      {promoteMsg && (
        <div className={`flex items-center gap-2 p-3 rounded-xl border text-sm ${
          promoteMsg.tipo === 'success' ? 'bg-green-50 text-green-700 border-green-200' :
          promoteMsg.tipo === 'error' ? 'bg-red-50 text-red-600 border-red-200' :
          'bg-blue-50 text-blue-700 border-blue-200'
        }`}>
          {promoteMsg.tipo === 'success' ? <CheckCircle className="w-4 h-4" /> :
           promoteMsg.tipo === 'error' ? <XCircle className="w-4 h-4" /> :
           <Database className="w-4 h-4" />}
          {promoteMsg.texto}
          <button onClick={() => setPromoteMsg(null)} className="ml-auto text-sm hover:underline">Cerrar</button>
        </div>
      )}

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="bg-white rounded-xl border border-slate-200 p-4 flex items-center gap-3">
          <div className="w-10 h-10 rounded-lg bg-amber-100 text-amber-600 flex items-center justify-center">
            <BarChart3 className="w-5 h-5" />
          </div>
          <div>
            <p className="text-2xl font-bold text-slate-800">{stats.total_ocurrencias}</p>
            <p className="text-xs text-slate-400">Ocurrencias totales</p>
          </div>
        </div>
        <div className="bg-white rounded-xl border border-slate-200 p-4 flex items-center gap-3">
          <div className="w-10 h-10 rounded-lg bg-blue-100 text-blue-600 flex items-center justify-center">
            <Database className="w-5 h-5" />
          </div>
          <div>
            <p className="text-2xl font-bold text-slate-800">{stats.entidades_unicas}</p>
            <p className="text-xs text-slate-400">Entidades únicas</p>
          </div>
        </div>
        <div className="bg-white rounded-xl border border-slate-200 p-4 flex items-center gap-3">
          <div className="w-10 h-10 rounded-lg bg-green-100 text-green-600 flex items-center justify-center">
            <FileText className="w-5 h-5" />
          </div>
          <div>
            <p className="text-2xl font-bold text-slate-800">{stats.documentos}</p>
            <p className="text-xs text-slate-400">Documentos procesados</p>
          </div>
        </div>
      </div>

      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3">
        <div className="flex flex-wrap items-center gap-3">
          <div className="relative">
            <Filter className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-400" />
            <select value={tipo} onChange={(e) => { setTipo(e.target.value); setPage(1); }} className="pl-10 pr-8 py-2 border border-slate-200 rounded-xl text-sm bg-white focus:outline-none focus:ring-2 focus:ring-amber-400 appearance-none">
              <option value="">Todos los tipos</option>
              {tiposStats.map((s) => (
                <option key={s.tipo} value={s.tipo}>{s.tipo} ({s.count})</option>
              ))}
            </select>
          </div>
          <input
            type="text"
            value={search}
            onChange={(e) => { setSearch(e.target.value); setPage(1); }}
            placeholder="Buscar entidad..."
            className="px-4 py-2 border border-slate-200 rounded-xl text-sm bg-white focus:outline-none focus:ring-2 focus:ring-amber-400 w-48"
          />
          <button onClick={fetchEntities} className="px-4 py-2 bg-amber-500 hover:bg-amber-600 text-white rounded-xl text-sm font-medium transition-colors">
            Cargar
          </button>
        </div>
        {entities.length > 0 && (
          <button onClick={() => {
            const headers = ['Entidad', 'Tipo', 'Ocurrencias', 'Documentos', 'Confianza'];
            const rows = entities.map(e => [e.texto, e.tipo, e.total_ocurrencias, e.total_documentos, (e.confianza * 100).toFixed(1) + '%']);
            const csv = [headers, ...rows].map(r => r.join(',')).join('\n');
            const blob = new Blob([csv], { type: 'text/csv' });
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url; a.download = `entidades_${tipo || 'todas'}.csv`; a.click();
            URL.revokeObjectURL(url);
          }} className="flex items-center gap-2 px-4 py-2 border border-slate-200 rounded-xl text-sm text-slate-600 hover:bg-slate-50 transition-colors">
            <Download className="w-4 h-4" /> Exportar CSV
          </button>
        )}
      </div>

      {error && <p className="text-sm text-red-500">{error}</p>}

      {loading ? (
        <div className="text-center py-12 text-slate-400">Cargando...</div>
      ) : entities.length === 0 ? (
        <div className="text-center py-12 text-slate-400 bg-white rounded-xl border border-slate-200">
          No hay entidades extraídas aún.
        </div>
      ) : (
        <>
          <div className="bg-white rounded-xl border border-slate-200 overflow-hidden">
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead className="bg-slate-50 border-b border-slate-200">
                  <tr>
                    <th className="px-4 py-3 text-left font-medium text-slate-500">Entidad</th>
                    <th className="px-4 py-3 text-left font-medium text-slate-500">Tipo</th>
                    <th className="px-4 py-3 text-right font-medium text-slate-500">Ocurrencias</th>
                    <th className="px-4 py-3 text-right font-medium text-slate-500">Documentos</th>
                    <th className="px-4 py-3 text-left font-medium text-slate-500">Confianza</th>
                    <th className="px-4 py-3 text-left font-medium text-slate-500">Documentos</th>
                    <th className="px-4 py-3 text-right font-medium text-slate-500">Acción</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {entities.map((e, i) => (
                    <tr key={i} className="hover:bg-slate-50 transition-colors">
                      <td className="px-4 py-3 font-medium text-slate-800">{e.texto}</td>
                      <td className="px-4 py-3">
                        <span className={`px-2 py-0.5 rounded-full text-xs font-medium ${badgeColor(e.tipo)}`}>{e.tipo}</span>
                      </td>
                      <td className="px-4 py-3 text-right">
                        <span className="font-semibold text-slate-700">{e.total_ocurrencias}</span>
                      </td>
                      <td className="px-4 py-3 text-right text-slate-600">{e.total_documentos}</td>
                      <td className="px-4 py-3">
                        <div className="flex items-center gap-2">
                          <div className="w-16 h-1.5 bg-slate-200 rounded-full overflow-hidden">
                            <div className="h-full bg-amber-500 rounded-full" style={{ width: `${(e.confianza || 0) * 100}%` }} />
                          </div>
                          <span className="text-xs text-slate-500">{(e.confianza * 100).toFixed(0)}%</span>
                        </div>
                      </td>
                      <td className="px-4 py-3">
                        <div className="flex flex-wrap gap-1 max-w-xs">
                          {(e.documentos || []).slice(0, 3).map((d, j) => (
                            <span key={j} className="px-1.5 py-0.5 bg-slate-100 text-slate-500 text-xs rounded truncate max-w-[120px]">{d}</span>
                          ))}
                          {(e.documentos || []).length > 3 && (
                            <span className="text-xs text-slate-400">+{e.documentos.length - 3}</span>
                          )}
                        </div>
                      </td>
                      <td className="px-4 py-3 text-right">
                        <button
                          onClick={() => handlePromote(e)}
                          disabled={promoting === e.texto + e.tipo}
                          className="flex items-center gap-1 px-2 py-1 text-xs border border-slate-200 rounded-lg hover:bg-amber-50 hover:border-amber-300 disabled:opacity-50 transition-colors ml-auto"
                        >
                          <Upload className="w-3 h-3" />
                          {promoting === e.texto + e.tipo ? '...' : 'Promover'}
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <div className="px-4 py-2 bg-slate-50 text-xs text-slate-400 border-t border-slate-200">
              {stats.entidades_unicas} entidad{stats.entidades_unicas !== 1 ? 'es' : ''} únicas — {stats.total_ocurrencias} ocurrencia{stats.total_ocurrencias !== 1 ? 's' : ''} totales
            </div>
          </div>

          {totalPages > 1 && (
            <div className="flex items-center justify-center gap-2">
              <button disabled={page <= 1} onClick={() => setPage((p) => p - 1)} className="px-3 py-1.5 text-sm border border-slate-200 rounded-lg hover:bg-slate-50 disabled:opacity-30">
                Anterior
              </button>
              <span className="text-sm text-slate-500">Página {page} de {totalPages}</span>
              <button disabled={page >= totalPages} onClick={() => setPage((p) => p + 1)} className="px-3 py-1.5 text-sm border border-slate-200 rounded-lg hover:bg-slate-50 disabled:opacity-30">
                Siguiente
              </button>
            </div>
          )}
        </>
      )}
    </div>
  );
}
