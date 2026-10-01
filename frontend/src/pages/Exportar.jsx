import { useEffect, useState } from 'react';
import { getDocumentos, getProyectos, exportDocumento, exportProyecto, exportDocumentoNeo4j } from '../api/client';
import { Download, FileText, Folder, Loader2 } from 'lucide-react';

export default function Exportar() {
  const [documentos, setDocumentos] = useState([]);
  const [proyectos, setProyectos] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [exporting, setExporting] = useState(null);

  useEffect(() => {
    Promise.all([getDocumentos(), getProyectos()])
      .then(([docs, proys]) => {
        setDocumentos(Array.isArray(docs) ? docs : docs?.items || []);
        setProyectos(Array.isArray(proys) ? proys : proys?.items || []);
      })
      .catch((err) => setError(err.response?.data?.detail || err.message))
      .finally(() => setLoading(false));
  }, []);

  const handleExport = async (key, fn) => {
    setExporting(key);
    try {
      await fn();
    } catch (err) {
      setError(err.response?.data?.detail || err.message);
    } finally {
      setExporting(null);
    }
  };

  const ExportBtn = ({ idKey, onClick, label }) => (
    <button
      onClick={onClick}
      disabled={exporting !== null}
      className="flex items-center gap-1 px-3 py-1.5 rounded-lg text-xs font-medium bg-slate-100 text-slate-700 hover:bg-amber-100 hover:text-amber-700 disabled:opacity-50 transition-colors"
    >
      {exporting === idKey ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : <Download className="w-3.5 h-3.5" />}
      {label}
    </button>
  );

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-slate-800">Exportar datos</h2>
        <p className="text-slate-500 mt-1">Descarga documentos con sus fichas y entidades, o proyectos completos</p>
      </div>

      {error && (
        <div className="p-3 rounded-xl border text-sm bg-red-50 text-red-600 border-red-200">{error}</div>
      )}

      {loading ? (
        <div className="flex justify-center py-12">
          <Loader2 className="w-8 h-8 text-slate-400 animate-spin" />
        </div>
      ) : (
        <>
          <div className="bg-white rounded-xl border border-slate-200">
            <div className="p-4 border-b border-slate-200 flex items-center gap-2">
              <Folder className="w-5 h-5 text-amber-600" />
              <h3 className="font-semibold text-slate-800">Proyectos</h3>
            </div>
            {proyectos.length === 0 ? (
              <p className="p-4 text-sm text-slate-500">No hay proyectos registrados.</p>
            ) : (
              <ul className="divide-y divide-slate-100">
                {proyectos.map((p) => (
                  <li key={p.id} className="flex items-center justify-between p-4">
                    <div>
                      <p className="font-medium text-slate-800">{p.nombre}</p>
                      <p className="text-xs text-slate-500">{p.tema || 'Sin tema'}</p>
                    </div>
                    <ExportBtn
                      idKey={`p-${p.id}`}
                      label="JSON"
                      onClick={() => handleExport(`p-${p.id}`, () => exportProyecto(p.id))}
                    />
                  </li>
                ))}
              </ul>
            )}
          </div>

          <div className="bg-white rounded-xl border border-slate-200">
            <div className="p-4 border-b border-slate-200 flex items-center gap-2">
              <FileText className="w-5 h-5 text-amber-600" />
              <h3 className="font-semibold text-slate-800">Documentos</h3>
            </div>
            {documentos.length === 0 ? (
              <p className="p-4 text-sm text-slate-500">No hay documentos registrados.</p>
            ) : (
              <ul className="divide-y divide-slate-100">
                {documentos.map((d) => (
                  <li key={d.id} className="flex items-center justify-between gap-4 p-4">
                    <div className="min-w-0">
                      <p className="font-medium text-slate-800 truncate">{d.nombre}</p>
                      <p className="text-xs text-slate-500">
                        {d.formato?.toUpperCase() || '?'} · {d.num_entidades ?? 0} entidades
                      </p>
                    </div>
                    <div className="flex gap-2 shrink-0">
                      <ExportBtn
                        idKey={`d-${d.id}-json`}
                        label="JSON"
                        onClick={() => handleExport(`d-${d.id}-json`, () => exportDocumento(d.id, 'json'))}
                      />
                      <ExportBtn
                        idKey={`d-${d.id}-csv`}
                        label="CSV entidades"
                        onClick={() => handleExport(`d-${d.id}-csv`, () => exportDocumento(d.id, 'csv'))}
                      />
                      <ExportBtn
                        idKey={`d-${d.id}-neo4j`}
                        label="Neo4j"
                        onClick={() => handleExport(`d-${d.id}-neo4j`, () => exportDocumentoNeo4j(d.id))}
                      />
                    </div>
                  </li>
                ))}
              </ul>
            )}
          </div>
        </>
      )}
    </div>
  );
}
