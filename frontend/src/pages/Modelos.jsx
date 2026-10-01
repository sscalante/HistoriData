import { useState, useEffect, useCallback } from 'react';
import { getEntities, createEntity, updateEntity, deleteEntity } from '../api/client';
import { Layers3, Plus, Trash2, Save, X, Search } from 'lucide-react';

const TIPOS = [
  { key: 'personas', label: 'Personas', fields: ['nombre', 'apellido', 'alias', 'nacionalidad'] },
  { key: 'cargos', label: 'Cargos', fields: ['nombre', 'tipo', 'periodo', 'descripcion'] },
  { key: 'fechas', label: 'Fechas', fields: ['texto', 'fecha_inicio', 'fecha_fin', 'tipo'] },
  { key: 'lugares', label: 'Lugares', fields: ['nombre', 'tipo', 'pais', 'region'] },
  { key: 'instituciones', label: 'Instituciones', fields: ['nombre', 'tipo', 'pais', 'fecha_fundacion'] },
  { key: 'eventos', label: 'Eventos', fields: ['titulo', 'fecha_inicio', 'fecha_fin', 'tipo'] },
];

export default function Modelos() {
  const [tipoSel, setTipoSel] = useState(TIPOS[0].key);
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [query, setQuery] = useState('');
  const [showForm, setShowForm] = useState(false);
  const [editing, setEditing] = useState(null);
  const [formData, setFormData] = useState({});

  const tipoInfo = TIPOS.find(t => t.key === tipoSel) || TIPOS[0];

  const fetchItems = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await getEntities(tipoSel, { per_page: 200, search: query || undefined });
      setItems(Array.isArray(data) ? data : data.items || []);
    } catch (err) {
      setError(err?.message || 'Error al cargar');
      setItems([]);
    } finally {
      setLoading(false);
    }
  }, [tipoSel, query]);

  useEffect(() => { fetchItems(); }, [fetchItems]);

  const resetForm = () => {
    setFormData({});
    setEditing(null);
    setShowForm(false);
  };

  const handleSave = async () => {
    try {
      if (editing) {
        await updateEntity(tipoSel, editing.id, formData);
      } else {
        await createEntity(tipoSel, formData);
      }
      resetForm();
      fetchItems();
    } catch (err) {
      setError(err?.message || 'Error al guardar');
    }
  };

  const handleEdit = (item) => {
    setEditing(item);
    setFormData({ ...item });
    setShowForm(true);
  };

  const handleDelete = async (id) => {
    if (!confirm('¿Eliminar registro?')) return;
    await deleteEntity(tipoSel, id);
    fetchItems();
  };

  const inputClass = 'w-full px-3 py-2 border border-slate-200 rounded-lg text-sm bg-white focus:outline-none focus:ring-2 focus:ring-amber-400';

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold text-slate-800 flex items-center gap-2"><Layers3 className="w-6 h-6 text-amber-600"/>Modelos Curados</h2>
          <p className="text-slate-500 mt-1">Gestión de catálogos curados de personas, cargos, fechas, lugares, instituciones y eventos</p>
        </div>
        <button onClick={() => { setEditing(null); setFormData({}); setShowForm(true); }} className="flex items-center gap-2 px-4 py-2 bg-amber-500 hover:bg-amber-600 text-white rounded-xl text-sm font-medium"><Plus className="w-4 h-4"/>Nuevo</button>
      </div>

      <div className="bg-white rounded-xl border border-slate-200 p-4">
        <div className="flex flex-wrap gap-2 mb-4">
          {TIPOS.map(t => (
            <button key={t.key} onClick={() => setTipoSel(t.key)} className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${tipoSel===t.key ? 'bg-slate-900 text-white' : 'bg-slate-100 text-slate-700 hover:bg-slate-200'}`}>{t.label}</button>
          ))}
        </div>
        <div className="flex items-center gap-2 mb-3">
          <div className="relative flex-1">
            <Search className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2"/>
            <input value={query} onChange={e=>setQuery(e.target.value)} placeholder="Buscar..." className="pl-9 pr-3 py-2 border border-slate-200 rounded-lg text-sm w-full"/>
          </div>
          <button onClick={fetchItems} className="px-3 py-2 border border-slate-200 rounded-lg text-sm">Buscar</button>
        </div>
      </div>

      {error && <div className="p-3 rounded-xl bg-red-50 text-red-600 border border-red-200 text-sm">{error}</div>}

      <div className="bg-white rounded-xl border border-slate-200 overflow-hidden">
        {loading ? (
          <div className="p-12 text-center text-slate-500">Cargando...</div>
        ) : items.length === 0 ? (
          <div className="p-12 text-center text-slate-500">Sin registros</div>
        ) : (
          <div className="overflow-x-auto">
            <table className="min-w-full text-sm">
              <thead className="bg-slate-50 text-slate-600">
                <tr>{tipoInfo.fields.map(f=> <th key={f} className="text-left px-4 py-2 font-medium capitalize">{f.replace('_',' ')}</th>)}<th className="px-4 py-2"></th></tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {items.slice(0,100).map(it => (
                  <tr key={it.id} className="hover:bg-slate-50">
                    {tipoInfo.fields.map(f => <td key={f} className="px-4 py-2 text-slate-700 truncate max-w-xs">{String(it[f] ?? '')}</td>)}
                    <td className="px-4 py-2 text-right">
                      <button onClick={()=>handleEdit(it)} className="text-amber-600 hover:underline mr-3">Editar</button>
                      <button onClick={()=>handleDelete(it.id)} className="text-rose-600 hover:underline"><Trash2 className="w-4 h-4 inline"/></button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {showForm && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-xl shadow-xl w-full max-w-xl">
            <div className="flex items-center justify-between p-4 border-b">
              <h3 className="font-semibold text-slate-800">{editing ? 'Editar' : 'Nuevo'} {tipoInfo.label.slice(0,-1)}</h3>
              <button onClick={resetForm} className="p-1 hover:bg-slate-100 rounded"><X className="w-4 h-4"/></button>
            </div>
            <div className="p-4 space-y-3 max-h-[60vh] overflow-auto">
              {tipoInfo.fields.map(f=>(
                <div key={f}>
                  <label className="text-xs text-slate-600 capitalize">{f.replace('_',' ')}</label>
                  <input value={formData[f] ?? ''} onChange={e=>setFormData({...formData, [f]: e.target.value})} className={inputClass}/>
                </div>
              ))}
            </div>
            <div className="p-4 border-t flex justify-end gap-2">
              <button onClick={resetForm} className="px-4 py-2 border rounded-lg text-sm">Cancelar</button>
              <button onClick={handleSave} className="px-4 py-2 bg-amber-500 text-white rounded-lg text-sm flex items-center gap-1"><Save className="w-4 h-4"/>Guardar</button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
