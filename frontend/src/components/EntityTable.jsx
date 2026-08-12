import { useState } from 'react';
import { ChevronDown, ChevronUp, ExternalLink, Trash2 } from 'lucide-react';

export default function EntityTable({ entities, onDelete, onSelect, tipo }) {
  const [sortKey, setSortKey] = useState('confianza');
  const [sortAsc, setSortAsc] = useState(false);

  if (!entities?.length) {
    return (
      <div className="text-center py-12 text-slate-400 bg-white rounded-xl border border-slate-200">
        No hay entidades extraídas aún.
      </div>
    );
  }

  const sorted = [...entities].sort((a, b) => {
    const va = a[sortKey] ?? '';
    const vb = b[sortKey] ?? '';
    if (typeof va === 'string') return sortAsc ? va.localeCompare(vb) : vb.localeCompare(va);
    return sortAsc ? va - vb : vb - va;
  });

  const toggleSort = (key) => {
    if (sortKey === key) setSortAsc(!sortAsc);
    else { setSortKey(key); setSortAsc(false); }
  };

  const SortIcon = ({ col }) =>
    sortKey === col ? (sortAsc ? <ChevronUp className="w-3 h-3 inline" /> : <ChevronDown className="w-3 h-3 inline" />) : null;

  const badgeColor = (tipo) => {
    const map = { persona: 'bg-blue-100 text-blue-700', lugar: 'bg-green-100 text-green-700', institucion: 'bg-purple-100 text-purple-700', evento: 'bg-orange-100 text-orange-700', fecha: 'bg-cyan-100 text-cyan-700', cargo: 'bg-pink-100 text-pink-700', concepto: 'bg-yellow-100 text-yellow-700' };
    return map[tipo] || 'bg-slate-100 text-slate-700';
  };

  return (
    <div className="bg-white rounded-xl border border-slate-200 overflow-hidden">
      <div className="overflow-x-auto">
        <table className="w-full text-sm">
          <thead className="bg-slate-50 border-b border-slate-200">
            <tr>
              {['texto', 'tipo', 'confianza', 'frecuencia', 'estrategias'].map((col) => (
                <th key={col} className="px-4 py-3 text-left font-medium text-slate-500 cursor-pointer select-none hover:text-slate-700" onClick={() => toggleSort(col)}>
                  {col.charAt(0).toUpperCase() + col.slice(1)} <SortIcon col={col} />
                </th>
              ))}
              <th className="px-4 py-3 text-right font-medium text-slate-500">Acciones</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {sorted.map((e, i) => (
              <tr key={i} className="hover:bg-slate-50 transition-colors">
                <td className="px-4 py-3 font-medium text-slate-800">{e.texto}</td>
                <td className="px-4 py-3">
                  <span className={`px-2 py-0.5 rounded-full text-xs font-medium ${badgeColor(e.tipo)}`}>{e.tipo}</span>
                </td>
                <td className="px-4 py-3">
                  <div className="flex items-center gap-2">
                    <div className="w-16 h-1.5 bg-slate-200 rounded-full overflow-hidden">
                      <div className="h-full bg-amber-500 rounded-full" style={{ width: `${(e.confianza || 0) * 100}%` }} />
                    </div>
                    <span className="text-xs text-slate-500">{(e.confianza * 100).toFixed(0)}%</span>
                  </div>
                </td>
                <td className="px-4 py-3 text-slate-600">{e.frecuencia}</td>
                <td className="px-4 py-3">
                  <div className="flex flex-wrap gap-1">
                    {(e.estrategias || []).slice(0, 3).map((s, j) => (
                      <span key={j} className="px-1.5 py-0.5 bg-slate-100 text-slate-500 text-xs rounded">{s.replace('Estrategia', '')}</span>
                    ))}
                  </div>
                </td>
                <td className="px-4 py-3 text-right">
                  <button onClick={() => onSelect?.(e)} className="p-1.5 hover:bg-blue-50 rounded text-slate-400 hover:text-blue-600" title="Ver detalle">
                    <ExternalLink className="w-4 h-4" />
                  </button>
                  <button onClick={() => onDelete?.(i)} className="p-1.5 hover:bg-red-50 rounded text-slate-400 hover:text-red-600 ml-1" title="Eliminar">
                    <Trash2 className="w-4 h-4" />
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <div className="px-4 py-2 bg-slate-50 text-xs text-slate-400 border-t border-slate-200">
        {entities.length} entidad{entities.length !== 1 ? 'es' : ''}
      </div>
    </div>
  );
}
