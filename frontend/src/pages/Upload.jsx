import { useState, useRef } from 'react';
import { Upload as UploadIcon, FileText, Loader2, CheckCircle, AlertCircle } from 'lucide-react';
import { uploadDocument, processDocument } from '../api/client';

export default function UploadPage() {
  const [file, setFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [processing, setProcessing] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const fileRef = useRef(null);

  const handleDrop = (e) => {
    e.preventDefault();
    const f = e.dataTransfer.files[0];
          if (f && (f.name.endsWith('.docx') || f.name.endsWith('.doc') || f.name.endsWith('.json'))) setFile(f);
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
      setResult({ type: 'processed', doc, entities: proc.entidades, resumen: proc.resumen });
    } catch (err) {
      setError(err.response?.data?.detail || err.message);
    } finally {
      setUploading(false);
      setProcessing(false);
    }
  };

  const reset = () => { setFile(null); setResult(null); setError(null); };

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
        <input ref={fileRef} type="file" accept=".doc,.docx,.json" className="hidden" onChange={(e) => setFile(e.target.files[0])} />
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
            <p className="text-sm text-slate-400 mt-1">Soporta .doc, .docx y .json</p>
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
          <div className="text-sm text-slate-600 space-y-1">
            <p>ID: {result.doc.id}</p>
            <p>Nombre: {result.doc.nombre || file?.name}</p>
          </div>
          {result.entities && (
            <>
              <div className="border-t border-slate-100 pt-4">
                <h4 className="font-medium text-slate-800 mb-2">Entidades extraídas: {result.entities.length}</h4>
                <div className="flex flex-wrap gap-2">
                  {result.resumen && Object.entries(result.resumen).map(([tipo, count]) => (
                    <span key={tipo} className="px-2 py-1 bg-slate-100 rounded-lg text-xs text-slate-600">
                      {tipo}: {count}
                    </span>
                  ))}
                </div>
              </div>
              <div className="max-h-48 overflow-y-auto space-y-1 border border-slate-100 rounded-lg p-2">
                {result.entities.slice(0, 50).map((e, i) => (
                  <div key={i} className="flex items-center gap-2 text-xs text-slate-600 py-0.5">
                    <span className="w-2 h-2 rounded-full bg-amber-400" />
                    <span className="font-medium">{e.texto}</span>
                    <span className="text-slate-400">({e.tipo}, {(e.confianza * 100).toFixed(0)}%)</span>
                  </div>
                ))}
              </div>
            </>
          )}
          <button onClick={reset} className="w-full py-2 text-sm text-slate-500 hover:text-slate-700 border border-slate-200 rounded-xl hover:bg-slate-50 transition-colors">
            Subir otro documento
          </button>
        </div>
      )}
    </div>
  );
}
