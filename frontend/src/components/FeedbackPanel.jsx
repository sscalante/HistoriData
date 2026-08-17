import { useState, useEffect } from 'react';
import { ThumbsUp, Pencil, X, Check } from 'lucide-react';

export default function FeedbackPanel({ entity, documentoId, onSubmit }) {
  const [accion, setAccion] = useState(null);
  const [textoCorregido, setTextoCorregido] = useState('');
  const [editando, setEditando] = useState(false);

  useEffect(() => {
    setAccion(null);
    setEditando(false);
    setTextoCorregido('');
  }, [entity?.texto]);

  if (!entity) return null;

  const handleAccion = (acc) => {
    setAccion(acc);
    if (acc === 'corregir') setEditando(true);
  };

  const confirmar = () => {
    const payload = {
      texto: editando ? textoCorregido : entity.texto,
      tipo: entity.tipo,
      confianza: accion === 'confirmar' ? 1.0 : entity.confianza,
    };
    onSubmit?.(documentoId, accion, payload);
    setAccion(null);
    setEditando(false);
    setTextoCorregido('');
  };

  const cancelar = () => {
    setAccion(null);
    setEditando(false);
    setTextoCorregido('');
  };

  return (
    <div className="bg-white rounded-xl border border-slate-200 p-4 space-y-3">
      <p className="font-medium text-slate-800 text-sm">¿Esta entidad es correcta?</p>
      <div className="flex items-center gap-2">
        <span className="px-2 py-1 bg-slate-100 rounded text-sm font-mono">{entity.texto}</span>
        <span className="text-xs text-slate-400">({entity.tipo})</span>
      </div>
      {editando && (
        <input
          type="text"
          value={textoCorregido}
          onChange={(e) => setTextoCorregido(e.target.value)}
          placeholder="Texto corregido..."
          className="w-full px-3 py-1.5 border border-slate-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-amber-400"
          autoFocus
        />
      )}
      <div className="flex flex-wrap gap-2">
        <button onClick={() => handleAccion('confirmar')} className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-sm transition-colors ${accion === 'confirmar' ? 'bg-green-600 text-white' : 'bg-green-50 text-green-600 hover:bg-green-100'}`}>
          <ThumbsUp className="w-4 h-4" /> Confirmar
        </button>
        <button onClick={() => handleAccion('corregir')} className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-sm transition-colors ${accion === 'corregir' ? 'bg-amber-600 text-white' : 'bg-amber-50 text-amber-600 hover:bg-amber-100'}`}>
          <Pencil className="w-4 h-4" /> Corregir
        </button>
        <button onClick={() => handleAccion('eliminar')} className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-sm transition-colors ${accion === 'eliminar' ? 'bg-red-600 text-white' : 'bg-red-50 text-red-600 hover:bg-red-100'}`}>
          <X className="w-4 h-4" /> Descartar
        </button>
        {accion && (
          <>
            <button onClick={confirmar} className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-sm bg-blue-600 text-white hover:bg-blue-700">
              <Check className="w-4 h-4" /> OK
            </button>
            <button onClick={cancelar} className="px-3 py-1.5 rounded-lg text-sm text-slate-500 hover:bg-slate-100">
              Cancelar
            </button>
          </>
        )}
      </div>
    </div>
  );
}
