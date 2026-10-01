import { useState, useRef, useEffect } from 'react';
import {
  Upload as UploadIcon, FileText, Loader2, CheckCircle, AlertCircle, Database,
  ThumbsUp, Pencil, X, Check, Plus, MessageSquare
} from 'lucide-react';
import {
  uploadDocument, processDocument, promoteEntitiesBatch,
  submitFeedback, getFeedbackStats, getLotes
} from '../api/client';

const MIN_RETRAIN = 50;
const TIPOS = ['persona', 'lugar', 'institucion', 'evento', 'concepto', 'cargo', 'fecha'];
const FEEDBACK_LABEL = { confirmar: 'Confirmada', corregir: 'Corregida', eliminar: 'Descartada' };

export default function UploadPage() {
  const [file, setFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [processing, setProcessing] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const [guardando, setGuardando] = useState(false);
  const [guardado, setGuardado] = useState(null);
  const [feedback, setFeedback] = useState({});
  const [editandoIdx, setEditandoIdx] = useState(null);
  const [corregidoTexto, setCorregidoTexto] = useState('');
  const [nuevoTexto, setNuevoTexto] = useState('');
  const [nuevoTipo, setNuevoTipo] = useState('persona');
  const [agregando, setAgregando] = useState(false);
  const [agregadas, setAgregadas] = useState([]);
  const [feedbackTotal, setFeedbackTotal] = useState(0);
  const [lotes, setLotes] = useState([]);
  const fileRef = useRef(null);

  const cargarLotes = () => {
    getLotes().then((l) => setLotes(Array.isArray(l) ? l : [])).catch(() => {});
  };

  useEffect(() => {
    getFeedbackStats()
      .then((s) => {
        const total = Object.values(s || {}).reduce(
          (acc, x) => acc + (x?.confirmados || 0) + (x?.corregidos || 0) + (x?.eliminados || 0), 0
        );
        setFeedbackTotal(total);
      })
      .catch(() => {});
    cargarLotes();
  }, []);

  const handleDrop = (e) => {
    e.preventDefault();
    const f = e.dataTransfer.files[0];
    if (f && ['.docx', '.doc', '.pdf', '.json', '.txt', '.md', '.pptx', '.xlsx', '.html', '.htm'].some(e => f.name.toLowerCase().endsWith(e))) setFile(f);
  };

  const handleUpload = async () => {
    if (!file) return;
    setUploading(true);
    setError(null);
    setResult(null);
    try {
      const fd = new FormData();
      fd.append('file', file);
      const doc = await uploadDocument(fd);
      setResult({ type: 'uploaded', doc });
      setProcessing(true);
      const proc = await processDocument(doc.id);
      setResult({ type: 'processed', doc, entities: proc.entidades, resumen: proc.resumen, requiereOcr: proc.requiere_ocr, pdfType: proc.pdf_type });
    } catch (err) {
      setError(err.response?.data?.detail || err.message);
    } finally {
      setUploading(false);
      setProcessing(false);
    }
  };

  const reset = () => {
    setFile(null); setResult(null); setError(null); setGuardado(null);
    setFeedback({}); setEditandoIdx(null); setAgregadas([]); setNuevoTexto('');
  };

  const enviarFeedback = async (idx, accion, entity) => {
    try {
      await submitFeedback(result.doc.id, { texto: entity.texto, accion, entity });
      setFeedback((prev) => ({ ...prev, [idx]: { accion } }));
      setFeedbackTotal((t) => t + 1);
    } catch (err) {
      setError(err.response?.data?.detail || err.message);
    }
  };

  const confirmar = (idx, e) => enviarFeedback(idx, 'confirmar', { texto: e.texto, tipo: e.tipo, confianza: 1.0 });
  const iniciarCorreccion = (idx, e) => { setEditandoIdx(idx); setCorregidoTexto(e.texto); };
  const guardarCorreccion = (idx, e) => {
    const t = corregidoTexto.trim();
    if (!t) return;
    enviarFeedback(idx, 'corregir', { texto: t, tipo: e.tipo, confianza: e.confianza });
    setEditandoIdx(null);
    setCorregidoTexto('');
  };
  const descartar = (idx, e) => enviarFeedback(idx, 'eliminar', { texto: e.texto, tipo: e.tipo });

  const agregarManual = async () => {
    const t = nuevoTexto.trim();
    if (!t) return;
    setAgregando(true);
    try {
      await submitFeedback(result.doc.id, { texto: t, accion: 'agregar', entity: { texto: t, tipo: nuevoTipo, confianza: 1.0 } });
      setAgregadas((prev) => [...prev, { texto: t, tipo: nuevoTipo }]);
      setNuevoTexto('');
      setFeedbackTotal((x) => x + 1);
    } catch (err) {
      setError(err.response?.data?.detail || err.message);
    } finally {
      setAgregando(false);
    }
  };

  const handleGuardar = async () => {
    if (!result?.entities?.length) return;
    setGuardando(true);
    setError(null);
    try {
      const entidades = result.entities
        .filter((_, i) => !feedback[i] || feedback[i].accion !== 'eliminar')
        .map((e) => ({ texto: e.texto, tipo: e.tipo }));
      const res = await promoteEntitiesBatch(entidades);
      setGuardado(res);
    } catch (err) {
      setError(err.response?.data?.detail || err.message);
    } finally {
      setGuardando(false);
    }
  };

  return (
    <div className="max-w-2xl mx-auto space-y-6">
      <div
        onDrop={handleDrop}
        onDragOver={(e) => e.preventDefault()}
        onClick={() => fileRef.current?.click()}
        className={`border-2 border-dashed rounded-xl p-12 text-center cursor-pointer transition-colors ${
          file ? 'border-amber-400 bg-amber-50' : 'border-slate-300 hover:border-amber-400 bg-white'
        }`}
      >
        <input ref={fileRef} type="file" accept=".doc,.docx,.json,.pdf,.txt,.md,.pptx,.xlsx,.html,.htm" className="hidden" onChange={(e) => setFile(e.target.files[0])} />
        {file ? (
          <div className="flex items-center justify-center gap-3">
            <FileText className="w-8 h-8 text-amber-500" />
            <div className="text-left">
              <p className="font-medium text-slate-800">{file.name}</p>
              <p className="text-sm text-slate-400">{(file.size / 1024).toFixed(1)} KB</p>
            </div>
          </div>
        ) : (
          <>
            <UploadIcon className="w-10 h-10 text-slate-300 mx-auto mb-3" />
    <p className="text-slate-600 font-medium">Arrastra un archivo aquí o haz clic para seleccionar</p>
            <p className="text-sm text-slate-400 mt-1">Soporta .doc, .docx, .pdf, .txt, .json, .md, .pptx, .xlsx y .html</p>
          </>
        )}
      </div>

      {file && !result && (
        <button onClick={handleUpload} disabled={uploading} className="w-full py-2.5 bg-amber-500 hover:bg-amber-600 disabled:bg-amber-300 text-white rounded-xl font-medium transition-colors flex items-center justify-center gap-2">
          {uploading ? <><Loader2 className="w-4 h-4 animate-spin" /> Subiendo...</> : <><UploadIcon className="w-4 h-4" /> Subir y Procesar</>}
        </button>
      )}

      {error && (
        <div className="flex items-center gap-2 p-3 bg-red-50 text-red-600 rounded-xl border border-red-200">
          <AlertCircle className="w-4 h-4" /> {error}
          <button onClick={() => setError(null)} className="ml-auto text-sm hover:underline">Cerrar</button>
        </div>
      )}

      {result && (
        <div className="bg-white rounded-xl border border-slate-200 p-6 space-y-4">
          <div className="flex items-center gap-2 text-green-600">
            <CheckCircle className="w-5 h-5" />
            <span className="font-medium">Documento procesado exitosamente</span>
          </div>
          {result.requiereOcr && (
            <div className="flex items-start gap-2 p-3 bg-amber-50 text-amber-700 rounded-xl border border-amber-200">
              <AlertCircle className="w-4 h-4 mt-0.5 shrink-0" />
              <div>
                <p className="font-medium">PDF sin texto extraíble ({result.pdfType})</p>
                <p className="text-sm">Este documento es escaneado o basado en imágenes y requiere OCR para extraer entidades.</p>
              </div>
            </div>
          )}
          <div className="text-sm text-slate-600 space-y-1">
            <p>ID: {result.doc.id}</p>
            <p>Nombre: {result.doc.nombre || file?.name}</p>
          </div>
          {result.entities && (
            <>
              <div className="border-t border-slate-100 pt-4">
                <h4 className="font-medium text-slate-800 mb-2">Entidades extraídas: {result.entities.length}</h4>
                <div className="flex flex-wrap gap-2 mb-3">
                  {result.resumen && Object.entries(result.resumen).map(([tipo, count]) => (
                    <span key={tipo} className="px-2 py-1 bg-slate-100 rounded-lg text-xs text-slate-600">
                      {tipo}: {count}
                    </span>
                  ))}
                </div>
                <div className="max-h-64 overflow-y-auto space-y-1 border border-slate-100 rounded-lg p-2">
                  {result.entities.slice(0, 50).map((e, i) => {
                    const fb = feedback[i];
                    const descartada = fb?.accion === 'eliminar';
                    return (
                      <div key={i} className={`flex items-center gap-2 text-xs py-1 ${descartada ? 'opacity-40' : ''}`}>
                        <span className="w-2 h-2 rounded-full bg-amber-400 shrink-0" />
                        <span className="font-medium truncate text-slate-600">{e.texto}</span>
                        <span className="text-slate-400 shrink-0">({e.tipo}, {(e.confianza * 100).toFixed(0)}%)</span>
                        <div className="ml-auto flex items-center gap-1 shrink-0">
                          {fb ? (
                            <span className="flex items-center gap-1 px-1.5 py-0.5 rounded bg-green-50 text-green-700">
                              <Check className="w-3 h-3" /> {FEEDBACK_LABEL[fb.accion]}
                            </span>
                          ) : editandoIdx === i ? (
                            <>
                              <input
                                type="text"
                                value={corregidoTexto}
                                onChange={(e) => setCorregidoTexto(e.target.value)}
                                onKeyDown={(ev) => { if (ev.key === 'Enter') guardarCorreccion(i, e); }}
                                className="w-32 px-2 py-0.5 border border-slate-200 rounded text-xs focus:outline-none focus:ring-1 focus:ring-amber-400"
                                autoFocus
                              />
                              <button onClick={() => guardarCorreccion(i, e)} className="p-1 rounded hover:bg-blue-50 text-blue-600" title="Guardar corrección">
                                <Check className="w-3.5 h-3.5" />
                              </button>
                              <button onClick={() => { setEditandoIdx(null); setCorregidoTexto(''); }} className="p-1 rounded hover:bg-slate-100 text-slate-400" title="Cancelar">
                                <X className="w-3.5 h-3.5" />
                              </button>
                            </>
                          ) : (
                            <>
                              <button onClick={() => confirmar(i, e)} className="p-1 rounded hover:bg-green-50 text-green-600" title="Confirmar entidad">
                                <ThumbsUp className="w-3.5 h-3.5" />
                              </button>
                              <button onClick={() => iniciarCorreccion(i, e)} className="p-1 rounded hover:bg-amber-50 text-amber-600" title="Corregir entidad">
                                <Pencil className="w-3.5 h-3.5" />
                              </button>
                              <button onClick={() => descartar(i, e)} className="p-1 rounded hover:bg-red-50 text-red-500" title="Descartar (blacklist)">
                                <X className="w-3.5 h-3.5" />
                              </button>
                            </>
                          )}
                        </div>
                      </div>
                    );
                  })}
                </div>
              </div>

              {!result.requiereOcr && (
                <div className="border-t border-slate-100 pt-4 space-y-3">
                  <div className="flex items-center justify-between text-xs">
                    <span className="font-medium text-slate-700 flex items-center gap-2">
                      <MessageSquare className="w-4 h-4 text-slate-400" /> Entrenamiento del modelo
                    </span>
                    <span className="text-slate-500">{feedbackTotal}/{MIN_RETRAIN} feedbacks para incorporar</span>
                  </div>
                  <div className="w-full h-1.5 bg-slate-200 rounded-full overflow-hidden">
                    <div className="h-full bg-amber-500 rounded-full transition-all" style={{ width: `${Math.min(100, (feedbackTotal / MIN_RETRAIN) * 100)}%` }} />
                  </div>
                  <div className="flex gap-2">
                    <input
                      type="text"
                      value={nuevoTexto}
                      onChange={(e) => setNuevoTexto(e.target.value)}
                      placeholder="Entidad no detectada..."
                      className="flex-1 px-3 py-1.5 border border-slate-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-amber-400"
                    />
                    <select value={nuevoTipo} onChange={(e) => setNuevoTipo(e.target.value)} className="px-2 py-1.5 border border-slate-200 rounded-lg text-sm bg-white focus:outline-none">
                      {TIPOS.map((t) => <option key={t} value={t}>{t}</option>)}
                    </select>
                    <button onClick={agregarManual} disabled={agregando || !nuevoTexto.trim()} className="flex items-center gap-1 px-3 py-1.5 bg-blue-500 hover:bg-blue-600 disabled:bg-blue-300 text-white rounded-lg text-sm font-medium transition-colors">
                      {agregando ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : <Plus className="w-3.5 h-3.5" />} Añadir
                    </button>
                  </div>
                  {agregadas.length > 0 && (
                    <div className="flex flex-wrap gap-1.5">
                      {agregadas.map((a, j) => (
                        <span key={j} className="px-2 py-0.5 bg-blue-50 text-blue-700 rounded-lg text-xs flex items-center gap-1">
                          <Check className="w-3 h-3" /> {a.texto} ({a.tipo})
                        </span>
                      ))}
                    </div>
                  )}
                </div>
              )}
            </>
          )}
          {result.entities && result.entities.length > 0 && !result.requiereOcr && (
            <div className="border-t border-slate-100 pt-4">
              <button
                onClick={handleGuardar}
                disabled={guardando}
                className="w-full py-2.5 bg-emerald-500 hover:bg-emerald-600 disabled:bg-emerald-300 text-white rounded-xl font-medium transition-colors flex items-center justify-center gap-2"
              >
                {guardando ? <><Loader2 className="w-4 h-4 animate-spin" /> Guardando...</> : <><Database className="w-4 h-4" /> Guardar entidades en la base de datos</>}
              </button>
              {guardado && (
                <div className="mt-3 p-3 bg-emerald-50 text-emerald-700 rounded-xl border border-emerald-200 text-sm">
                  <p className="font-medium flex items-center gap-2"><CheckCircle className="w-4 h-4" /> Entidades guardadas</p>
                  <p className="mt-1 text-emerald-600">
                    {guardado.promovidas} nuevas · {guardado.ya_existen} ya existían · {guardado.no_soportadas} sin soporte
                  </p>
                </div>
              )}
            </div>
          )}
          <button onClick={reset} className="w-full py-2 text-sm text-slate-500 hover:text-slate-700 border border-slate-200 rounded-xl hover:bg-slate-50 transition-colors">
            Subir otro documento
          </button>
        </div>
      )}

      {lotes.length > 0 && !result && (
        <div className="bg-white rounded-xl border border-slate-200 overflow-hidden">
          <div className="p-4 border-b border-slate-100 flex items-center justify-between">
            <h3 className="font-medium text-slate-800 text-sm">Últimas importaciones</h3>
            <button onClick={cargarLotes} className="text-xs text-amber-600 hover:underline">Actualizar</button>
          </div>
          <ul className="divide-y divide-slate-100 max-h-64 overflow-y-auto">
            {lotes.map((l) => (
              <li key={l.id} className="flex items-center justify-between px-4 py-2.5">
                <div className="min-w-0">
                  <p className="text-sm text-slate-700 truncate">{l.nombre}</p>
                  <p className="text-xs text-slate-400">{l.creado ? new Date(l.creado).toLocaleString() : '-'}</p>
                </div>
                <span className={`ml-3 shrink-0 px-2 py-0.5 rounded-full text-xs font-medium ${l.procesado ? 'bg-green-100 text-green-700' : 'bg-slate-100 text-slate-500'}`}>
                  {l.procesado ? 'Procesado' : 'Pendiente'}
                </span>
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
