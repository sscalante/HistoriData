import { useState, useEffect, useCallback } from 'react';
import {
  getNotas, createNota, deleteNota,
  getDocumentos, deleteDocumento, updateEntity,
  getRelaciones, createRelacion, deleteRelacion,
  getProyectos, asignarDocumentoAProyecto,
} from '../api/client';
import { FileText, GitMerge, StickyNote, Plus, Trash2, X, Pencil, Save } from 'lucide-react';

const TABS = [
  { key: 'notas', label: 'Notas', icon: StickyNote },
  { key: 'relaciones', label: 'Relaciones', icon: GitMerge },
  { key: 'documentos', label: 'Documentos', icon: FileText },
];

export default function CrudPage() {
  const [tab, setTab] = useState('notas');
  const [notas, setNotas] = useState([]);
  const [relaciones, setRelaciones] = useState([]);
  const [documentos, setDocumentos] = useState([]);
  const [proyectos, setProyectos] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [showForm, setShowForm] = useState(false);

  const fetchAll = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const [n, r, d, p] = await Promise.all([
        getNotas({ per_page: 100 }).catch(() => []),
        getRelaciones({ per_page: 100 }).catch(() => []),
        getDocumentos({ per_page: 100 }).catch(() => []),
        getProyectos().catch(() => []),
      ]);
      setNotas(Array.isArray(n) ? n : []);
      setRelaciones(Array.isArray(r) ? r : []);
      setDocumentos(Array.isArray(d) ? d : []);
      setProyectos(Array.isArray(p) ? p : []);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => { fetchAll(); }, [fetchAll]);

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h2 className="text-lg font-semibold text-slate-800">Gestión de Registros</h2>
        <div className="flex gap-2">
          <button onClick={() => setShowForm(!showForm)} className="flex items-center gap-1.5 px-4 py-2 bg-amber-500 hover:bg-amber-600 text-white rounded-xl text-sm font-medium transition-colors">
            <Plus className="w-4 h-4" /> Nuevo
          </button>
          <button onClick={fetchAll} disabled={loading} className="px-4 py-2 border border-slate-200 rounded-xl text-sm text-slate-600 hover:bg-slate-50 disabled:opacity-50">
            Actualizar
          </button>
        </div>
      </div>

      {error && (
        <div className="p-3 rounded-xl bg-red-50 text-red-600 border border-red-200 text-sm">{error}</div>
      )}

      <div className="flex gap-1 bg-slate-100 rounded-xl p-1">
        {TABS.map((t) => (
          <button
            key={t.key}
            onClick={() => { setTab(t.key); setShowForm(false); }}
            className={`flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium transition-colors flex-1 justify-center ${
              tab === t.key ? 'bg-white text-slate-800 shadow-sm' : 'text-slate-500 hover:text-slate-700'
            }`}
          >
            <t.icon className="w-4 h-4" />
            {t.label}
          </button>
        ))}
      </div>

      {showForm && tab === 'notas' && <NotaForm onCreated={() => { setShowForm(false); fetchAll(); }} />}
      {showForm && tab === 'relaciones' && <RelacionForm onCreated={() => { setShowForm(false); fetchAll(); }} />}

      <div className="bg-white rounded-xl border border-slate-200 overflow-hidden">
        {tab === 'notas' && <NotasTable notas={notas} onDelete={async (id) => { await deleteNota(id); fetchAll(); }} />}
        {tab === 'relaciones' && <RelacionesTable relaciones={relaciones} onDelete={async (id) => { await deleteRelacion(id); fetchAll(); }} />}
        {tab === 'documentos' && <DocumentosTable documentos={documentos} proyectos={proyectos} onDelete={async (id) => { await deleteDocumento(id); fetchAll(); }} onUpdated={fetchAll} />}
      </div>
    </div>
  );
}

function NotaForm({ onCreated }) {
  const [texto, setTexto] = useState('');
  const [tipo, setTipo] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!texto.trim()) return;
    setSubmitting(true);
    try {
      await createNota({ texto: texto.trim(), tipo: tipo.trim() || null });
      onCreated();
    } catch (err) {
      alert(err.response?.data?.detail || err.message);
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="bg-white rounded-xl border border-slate-200 p-4 space-y-3">
      <h3 className="text-sm font-medium text-slate-700">Nueva Nota</h3>
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
        <input type="text" value={texto} onChange={(e) => setTexto(e.target.value)} placeholder="Texto de la nota..." className="sm:col-span-2 px-3 py-2 border border-slate-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-amber-400" autoFocus />
        <input type="text" value={tipo} onChange={(e) => setTipo(e.target.value)} placeholder="Tipo (opcional)" className="px-3 py-2 border border-slate-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-amber-400" />
      </div>
      <div className="flex gap-2">
        <button type="submit" disabled={submitting || !texto.trim()} className="px-4 py-1.5 bg-amber-500 hover:bg-amber-600 text-white rounded-lg text-sm disabled:opacity-50">
          {submitting ? 'Guardando...' : 'Guardar'}
        </button>
        <button type="button" onClick={onCreated} className="px-4 py-1.5 text-sm text-slate-500 hover:bg-slate-100 rounded-lg">Cancelar</button>
      </div>
    </form>
  );
}

function RelacionForm({ onCreated }) {
  const [tipoA, setTipoA] = useState('persona');
  const [tipoB, setTipoB] = useState('persona');
  const [tipoRel, setTipoRel] = useState('coocurre');
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setSubmitting(true);
    try {
      await createRelacion({ tipo_a: tipoA, id_a: 0, tipo_b: tipoB, id_b: 0, tipo_relacion: tipoRel, peso: 1 });
      onCreated();
    } catch (err) {
      alert(err.response?.data?.detail || err.message);
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="bg-white rounded-xl border border-slate-200 p-4 space-y-3">
      <h3 className="text-sm font-medium text-slate-700">Nueva Relación</h3>
      <div className="flex flex-wrap items-end gap-3">
        <div>
          <label className="text-xs text-slate-400">Tipo A</label>
          <select value={tipoA} onChange={(e) => setTipoA(e.target.value)} className="block w-full px-3 py-2 border border-slate-200 rounded-lg text-sm">
            {['persona','lugar','institucion','evento','concepto','fecha','cargo'].map(t => <option key={t} value={t}>{t}</option>)}
          </select>
        </div>
        <div>
          <label className="text-xs text-slate-400">Tipo Relación</label>
          <select value={tipoRel} onChange={(e) => setTipoRel(e.target.value)} className="block w-full px-3 py-2 border border-slate-200 rounded-lg text-sm">
            {['coocurre','gobernante','aliado','enemigo'].map(t => <option key={t} value={t}>{t}</option>)}
          </select>
        </div>
        <div>
          <label className="text-xs text-slate-400">Tipo B</label>
          <select value={tipoB} onChange={(e) => setTipoB(e.target.value)} className="block w-full px-3 py-2 border border-slate-200 rounded-lg text-sm">
            {['persona','lugar','institucion','evento','concepto','fecha','cargo'].map(t => <option key={t} value={t}>{t}</option>)}
          </select>
        </div>
        <button type="submit" disabled={submitting} className="px-4 py-2 bg-amber-500 hover:bg-amber-600 text-white rounded-lg text-sm disabled:opacity-50">
          {submitting ? '...' : 'Crear'}
        </button>
        <button type="button" onClick={onCreated} className="px-4 py-2 text-sm text-slate-500 hover:bg-slate-100 rounded-lg">Cancelar</button>
      </div>
    </form>
  );
}

function NotasTable({ notas, onDelete }) {
  if (notas.length === 0) return <EmptyState icon={StickyNote} text="No hay notas" />;
  return (
    <div className="overflow-x-auto">
      <table className="w-full text-sm">
        <thead className="bg-slate-50 border-b border-slate-200">
          <tr>
            <th className="px-4 py-3 text-left font-medium text-slate-500">ID</th>
            <th className="px-4 py-3 text-left font-medium text-slate-500">Texto</th>
            <th className="px-4 py-3 text-left font-medium text-slate-500">Tipo</th>
            <th className="px-4 py-3 text-right font-medium text-slate-500">Acción</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-slate-100">
          {notas.map((n) => (
            <tr key={n.id} className="hover:bg-slate-50">
              <td className="px-4 py-3 text-slate-400">{n.id}</td>
              <td className="px-4 py-3 text-slate-800 max-w-md truncate">{n.texto}</td>
              <td className="px-4 py-3"><span className="px-2 py-0.5 bg-slate-100 text-slate-600 rounded text-xs">{n.tipo || '-'}</span></td>
              <td className="px-4 py-3 text-right">
                <button onClick={() => onDelete(n.id)} className="p-1.5 text-red-400 hover:text-red-600 hover:bg-red-50 rounded-lg transition-colors"><Trash2 className="w-4 h-4" /></button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function RelacionesTable({ relaciones, onDelete }) {
  if (relaciones.length === 0) return <EmptyState icon={GitMerge} text="No hay relaciones" />;
  const tipoBadge = (t) => {
    const m = { persona: 'bg-blue-100 text-blue-700', lugar: 'bg-green-100 text-green-700', institucion: 'bg-purple-100 text-purple-700' };
    return m[t] || 'bg-slate-100 text-slate-600';
  };
  return (
    <div className="overflow-x-auto">
      <table className="w-full text-sm">
        <thead className="bg-slate-50 border-b border-slate-200">
          <tr>
            <th className="px-4 py-3 text-left font-medium text-slate-500">ID</th>
            <th className="px-4 py-3 text-left font-medium text-slate-500">Tipo A</th>
            <th className="px-4 py-3 text-left font-medium text-slate-500">Tipo B</th>
            <th className="px-4 py-3 text-left font-medium text-slate-500">Relación</th>
            <th className="px-4 py-3 text-right font-medium text-slate-500">Peso</th>
            <th className="px-4 py-3 text-right font-medium text-slate-500">Acción</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-slate-100">
          {relaciones.map((r) => (
            <tr key={r.id} className="hover:bg-slate-50">
              <td className="px-4 py-3 text-slate-400">{r.id}</td>
              <td className="px-4 py-3"><span className={`px-2 py-0.5 rounded text-xs font-medium ${tipoBadge(r.tipo_a)}`}>{r.tipo_a}</span></td>
              <td className="px-4 py-3"><span className={`px-2 py-0.5 rounded text-xs font-medium ${tipoBadge(r.tipo_b)}`}>{r.tipo_b}</span></td>
              <td className="px-4 py-3 text-slate-700">{r.tipo_relacion}</td>
              <td className="px-4 py-3 text-right font-semibold text-slate-700">{r.peso}</td>
              <td className="px-4 py-3 text-right">
                <button onClick={() => onDelete(r.id)} className="p-1.5 text-red-400 hover:text-red-600 hover:bg-red-50 rounded-lg transition-colors"><Trash2 className="w-4 h-4" /></button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

const FICHA_CAMPOS = [
  ['signatura', 'Signatura'],
  ['fondo', 'Fondo'],
  ['coleccion', 'Colección'],
  ['serie', 'Serie'],
  ['legajo', 'Legajo'],
  ['expediente', 'Expediente'],
  ['folio_inicio', 'Folio inicio'],
  ['folio_fin', 'Folio fin'],
  ['repositorio', 'Repositorio'],
  ['fecha_documento', 'Fecha documento'],
  ['lugar_expedicion', 'Lugar expedición'],
  ['tipo_documental', 'Tipo documental'],
  ['idioma', 'Idioma'],
  ['soporte', 'Soporte'],
];

function DocumentosTable({ documentos, proyectos = [], onDelete, onUpdated }) {
  const [editando, setEditando] = useState(null);
  const [form, setForm] = useState({});
  const [guardando, setGuardando] = useState(false);
  const [asignando, setAsignando] = useState(null);

  if (documentos.length === 0) return <EmptyState icon={FileText} text="No hay documentos" />;

  const nombreProyecto = (id) => proyectos.find(p => p.id === id)?.nombre || '';

  const asignar = async (doc, proyectoId) => {
    setAsignando(doc.id);
    try {
      if (proyectoId === '') {
        await updateEntity('documentos', doc.id, { ...doc, proyecto_id: null });
      } else {
        await asignarDocumentoAProyecto(Number(proyectoId), doc.id);
      }
      if (onUpdated) onUpdated();
    } catch (err) {
      alert(err.response?.data?.detail || err.message);
    } finally {
      setAsignando(null);
    }
  };

  const abrirEditor = (doc) => {
    const inicial = {};
    for (const [k] of FICHA_CAMPOS) inicial[k] = doc[k] ?? '';
    inicial.nombre = doc.nombre || '';
    setForm(inicial);
    setEditando(doc);
  };

  const guardar = async () => {
    if (!editando) return;
    setGuardando(true);
    try {
      const payload = { ...form };
      for (const k of Object.keys(payload)) if (payload[k] === '') payload[k] = null;
      await updateEntity('documentos', editando.id, payload);
      setEditando(null);
      if (onUpdated) onUpdated();
    } catch (err) {
      alert(err.response?.data?.detail || err.message);
    } finally {
      setGuardando(false);
    }
  };

  const inputCls = 'w-full px-3 py-2 border border-slate-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-amber-400';

  return (
    <>
      <div className="overflow-x-auto">
        <table className="w-full text-sm">
          <thead className="bg-slate-50 border-b border-slate-200">
            <tr>
              <th className="px-4 py-3 text-left font-medium text-slate-500">ID</th>
              <th className="px-4 py-3 text-left font-medium text-slate-500">Nombre</th>
              <th className="px-4 py-3 text-left font-medium text-slate-500">Signatura</th>
              <th className="px-4 py-3 text-left font-medium text-slate-500">Proyecto</th>
              <th className="px-4 py-3 text-left font-medium text-slate-500">Estado</th>
              <th className="px-4 py-3 text-left font-medium text-slate-500">Creado</th>
              <th className="px-4 py-3 text-right font-medium text-slate-500">Acciones</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {documentos.map((d) => (
              <tr key={d.id} className="hover:bg-slate-50">
                <td className="px-4 py-3 text-slate-400">{d.id}</td>
                <td className="px-4 py-3 text-slate-800">{d.nombre}</td>
                <td className="px-4 py-3 text-slate-500 text-xs">{d.signatura || d.legajo || '-'}</td>
                <td className="px-4 py-3">
                  <select
                    value={d.proyecto_id ?? ''}
                    disabled={asignando === d.id}
                    onChange={(e) => asignar(d, e.target.value)}
                    className="px-2 py-1 border border-slate-200 rounded-lg text-xs bg-white focus:outline-none focus:ring-2 focus:ring-amber-400 disabled:opacity-50"
                  >
                    <option value="">— Sin proyecto —</option>
                    {proyectos.map((p) => <option key={p.id} value={p.id}>{p.nombre}</option>)}
                  </select>
                </td>
                <td className="px-4 py-3">
                  <span className={`px-2 py-0.5 rounded-full text-xs font-medium ${d.procesado ? 'bg-green-100 text-green-700' : 'bg-slate-100 text-slate-500'}`}>
                    {d.procesado ? 'Procesado' : 'Pendiente'}
                  </span>
                </td>
                <td className="px-4 py-3 text-slate-400 text-xs">{d.creado ? new Date(d.creado).toLocaleDateString() : '-'}</td>
                <td className="px-4 py-3 text-right">
                  <button onClick={() => abrirEditor(d)} title="Editar ficha archivística" className="p-1.5 text-amber-500 hover:text-amber-600 hover:bg-amber-50 rounded-lg transition-colors"><Pencil className="w-4 h-4" /></button>
                  <button onClick={() => onDelete(d.id)} className="p-1.5 text-red-400 hover:text-red-600 hover:bg-red-50 rounded-lg transition-colors"><Trash2 className="w-4 h-4" /></button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {editando && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-xl shadow-xl w-full max-w-2xl">
            <div className="flex items-center justify-between p-4 border-b border-slate-200">
              <div>
                <h3 className="font-semibold text-slate-800">Ficha archivística</h3>
                <p className="text-xs text-slate-500 truncate max-w-md">{editando.nombre}</p>
              </div>
              <button onClick={() => setEditando(null)} className="p-1 hover:bg-slate-100 rounded"><X className="w-4 h-4" /></button>
            </div>
            <div className="p-4 grid grid-cols-1 sm:grid-cols-2 gap-3 max-h-[60vh] overflow-auto">
              <div className="sm:col-span-2">
                <label className="text-xs text-slate-600">Nombre</label>
                <input value={form.nombre} onChange={(e) => setForm({ ...form, nombre: e.target.value })} className={inputCls} />
              </div>
              {FICHA_CAMPOS.map(([k, label]) => (
                <div key={k}>
                  <label className="text-xs text-slate-600">{label}</label>
                  <input value={form[k]} onChange={(e) => setForm({ ...form, [k]: e.target.value })} className={inputCls} />
                </div>
              ))}
            </div>
            <div className="p-4 border-t border-slate-200 flex justify-end gap-2">
              <button onClick={() => setEditando(null)} className="px-4 py-2 border border-slate-200 rounded-lg text-sm text-slate-600 hover:bg-slate-50">Cancelar</button>
              <button onClick={guardar} disabled={guardando} className="px-4 py-2 bg-amber-500 hover:bg-amber-600 text-white rounded-lg text-sm flex items-center gap-1 disabled:opacity-50">
                <Save className="w-4 h-4" /> {guardando ? 'Guardando...' : 'Guardar'}
              </button>
            </div>
          </div>
        </div>
      )}
    </>
  );
}

function EmptyState({ icon: Icon, text }) {
  return (
    <div className="text-center py-12 text-slate-400">
      <Icon className="w-10 h-10 mx-auto mb-2 text-slate-300" />
      <p>{text}</p>
    </div>
  );
}
