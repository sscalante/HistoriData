import { useState, useEffect } from 'react';
import { getKBInfo, getKBModules, activateKBModule, reloadKB } from '../api/client';
import { Database, Layers, RefreshCw, Check, AlertCircle } from 'lucide-react';

export default function KBPage() {
  const [info, setInfo] = useState(null);
  const [modulos, setModulos] = useState([]);
  const [loading, setLoading] = useState(false);
  const [msg, setMsg] = useState(null);

  const cargar = async () => {
    setLoading(true);
    try {
      const [i, m] = await Promise.all([getKBInfo(), getKBModules()]);
      setInfo(i);
      setModulos(Array.isArray(m) ? m : []);
    } catch { }
    finally { setLoading(false); }
  };

  useEffect(() => { cargar(); }, []);

  const activar = async (nombre) => {
    try {
      await activateKBModule(nombre);
      setMsg({ tipo: 'success', texto: `Módulo "${nombre}" activado` });
      await cargar();
    } catch (err) {
      setMsg({ tipo: 'error', texto: err.response?.data?.detail || err.message });
    }
  };

  const recargar = async () => {
    try {
      await reloadKB();
      setMsg({ tipo: 'success', texto: 'Base de conocimiento recargada' });
      await cargar();
    } catch (err) {
      setMsg({ tipo: 'error', texto: err.message });
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h3 className="font-semibold text-slate-800">Base de Conocimiento</h3>
          <p className="text-sm text-slate-500">Gestiona el vocabulario y módulos temáticos del NLP</p>
        </div>
        <button onClick={recargar} disabled={loading} className="flex items-center gap-2 px-4 py-2 bg-amber-500 hover:bg-amber-600 disabled:bg-amber-300 text-white rounded-xl text-sm font-medium transition-colors">
          <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
          Recargar KB
        </button>
      </div>

      {msg && (
        <div className={`flex items-center gap-2 p-3 rounded-xl border text-sm ${
          msg.tipo === 'success' ? 'bg-green-50 text-green-700 border-green-200' : 'bg-red-50 text-red-600 border-red-200'
        }`}>
          {msg.tipo === 'success' ? <Check className="w-4 h-4" /> : <AlertCircle className="w-4 h-4" />}
          {msg.texto}
          <button onClick={() => setMsg(null)} className="ml-auto text-sm hover:underline">Cerrar</button>
        </div>
      )}

      {info && (
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          {[
            { label: 'Tratamientos', value: info.tratamientos, color: 'bg-blue-50 text-blue-600' },
            { label: 'Cargos', value: info.cargos, color: 'bg-purple-50 text-purple-600' },
            { label: 'Personas conocidas', value: info.personas_conocidas, color: 'bg-green-50 text-green-600' },
            { label: 'Lugares', value: info.lugares, color: 'bg-amber-50 text-amber-600' },
            { label: 'Instituciones', value: info.instituciones, color: 'bg-red-50 text-red-600' },
            { label: 'Eventos', value: info.eventos_historicos, color: 'bg-cyan-50 text-cyan-600' },
            { label: 'Conceptos', value: info.conceptos_historicos, color: 'bg-pink-50 text-pink-600' },
            { label: 'Módulos activos', value: info.modulos_activos?.length || 0, color: 'bg-slate-50 text-slate-600' },
          ].map((item) => (
            <div key={item.label} className="bg-white rounded-xl border border-slate-200 p-4 flex items-center gap-3">
              <div className={`w-10 h-10 rounded-lg ${item.color} flex items-center justify-center`}>
                <Database className="w-5 h-5" />
              </div>
              <div>
                <p className="text-2xl font-bold text-slate-800">{item.value}</p>
                <p className="text-xs text-slate-400">{item.label}</p>
              </div>
            </div>
          ))}
        </div>
      )}

      <div className="bg-white rounded-xl border border-slate-200 p-6">
        <h4 className="font-semibold text-slate-800 mb-4 flex items-center gap-2">
          <Layers className="w-5 h-5 text-amber-500" />
          Módulos Temáticos Disponibles
        </h4>
        <p className="text-sm text-slate-500 mb-4">
          Los módulos amplían la base de conocimiento con datos específicos de una época o región histórica.
        </p>
        {modulos.length === 0 ? (
          <div className="text-center py-8 text-slate-400">
            <Layers className="w-8 h-8 mx-auto mb-2 opacity-50" />
            <p>No hay módulos disponibles en kb_modulos/</p>
            <p className="text-xs mt-1">Coloca archivos .json en backend/data/kb_modulos/</p>
          </div>
        ) : (
          <div className="space-y-3">
            {modulos.map((m) => (
              <div key={m.nombre} className="flex items-center justify-between p-4 bg-slate-50 rounded-xl border border-slate-100">
                <div className="flex-1">
                  <div className="flex items-center gap-2">
                    <h5 className="font-medium text-slate-800">{m.nombre}</h5>
                    {m.activo && (
                      <span className="px-2 py-0.5 bg-green-100 text-green-700 rounded-full text-xs font-medium">Activo</span>
                    )}
                  </div>
                  {m.descripcion && <p className="text-sm text-slate-500 mt-1">{m.descripcion}</p>}
                  <div className="flex gap-3 mt-2 text-xs text-slate-400">
                    {m.personas > 0 && <span>{m.personas} personas</span>}
                    {m.lugares > 0 && <span>{m.lugares} lugares</span>}
                    {m.instituciones > 0 && <span>{m.instituciones} instituciones</span>}
                    {m.eventos > 0 && <span>{m.eventos} eventos</span>}
                    {m.conceptos > 0 && <span>{m.conceptos} conceptos</span>}
                  </div>
                </div>
                {!m.activo && (
                  <button onClick={() => activar(m.nombre)} className="px-4 py-2 bg-amber-500 hover:bg-amber-600 text-white rounded-xl text-sm font-medium transition-colors">
                    Activar
                  </button>
                )}
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
