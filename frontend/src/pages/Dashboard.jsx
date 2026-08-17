import { useEffect, useState } from 'react';
import { getAnalytics, getTopEntities, getFeedbackStats, getCooccurrence, getTimeline } from '../api/client';
import StatsGrid from '../components/StatsGrid';
import { EntityBarChart, EntityPieChart } from '../components/Charts';
import NetworkGraph from '../components/NetworkGraph';

export default function Dashboard() {
  const [analytics, setAnalytics] = useState(null);
  const [top, setTop] = useState([]);
  const [feedback, setFeedback] = useState(null);
  const [cooccurrence, setCooccurrence] = useState(null);
  const [timeline, setTimeline] = useState(null);
  const [tipoRed, setTipoRed] = useState('personas');

  useEffect(() => {
    getAnalytics().then(setAnalytics).catch(() => {});
    getTopEntities().then(setTop).catch(() => {});
    getFeedbackStats().then(setFeedback).catch(() => {});
    getCooccurrence(tipoRed).then(setCooccurrence).catch(() => {});
    getTimeline().then(setTimeline).catch(() => {});
  }, []);

  useEffect(() => {
    getCooccurrence(tipoRed).then(setCooccurrence).catch(() => {});
  }, [tipoRed]);

  const barData = top?.slice?.(0, 10) || [];
  const pieData = analytics ? Object.entries(analytics).filter(([k]) => !['total', 'documentos'].includes(k)).map(([name, value]) => ({ name, value: value || 0 })) : [];

  return (
    <div className="space-y-6">
      <StatsGrid data={analytics} />
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white rounded-xl border border-slate-200 p-6">
          <h3 className="font-semibold text-slate-800 mb-4">Top 10 Entidades</h3>
          <EntityBarChart data={barData} />
        </div>
        <div className="bg-white rounded-xl border border-slate-200 p-6">
          <h3 className="font-semibold text-slate-800 mb-4">Distribución por Tipo</h3>
          <EntityPieChart data={pieData} />
        </div>
      </div>

      <div className="bg-white rounded-xl border border-slate-200 p-6">
        <div className="flex items-center justify-between mb-4">
          <h3 className="font-semibold text-slate-800">Red de Co-ocurrencias</h3>
          <select value={tipoRed} onChange={(e) => setTipoRed(e.target.value)} className="px-3 py-1.5 border border-slate-200 rounded-lg text-sm bg-white focus:outline-none focus:ring-2 focus:ring-amber-400">
            <option value="personas">Personas</option>
            <option value="lugares">Lugares</option>
            <option value="instituciones">Instituciones</option>
            <option value="eventos">Eventos</option>
          </select>
        </div>
        {cooccurrence && (
          <NetworkGraph data={cooccurrence} width={700} height={350} />
        )}
      </div>

      {timeline && timeline.por_anio?.length > 0 && (
        <div className="bg-white rounded-xl border border-slate-200 p-6">
          <h3 className="font-semibold text-slate-800 mb-4">Línea Temporal de Fechas ({timeline.total_fechas} fechas detectadas)</h3>
          <div className="flex items-end gap-1 h-32">
            {timeline.por_anio.map((item) => {
              const maxCant = Math.max(...timeline.por_anio.map(i => i.cantidad));
              const h = maxCant > 0 ? (item.cantidad / maxCant) * 100 : 0;
              return (
                <div key={item.anio} className="flex flex-col items-center flex-1 min-w-[30px]">
                  <span className="text-[9px] text-slate-500 mb-1">{item.cantidad}</span>
                  <div className="w-full bg-amber-400 rounded-t" style={{ height: `${h}%` }} />
                  <span className="text-[9px] text-slate-400 mt-1">{item.anio}</span>
                </div>
              );
            })}
          </div>
        </div>
      )}

      {feedback && (
        <div className="bg-white rounded-xl border border-slate-200 p-6">
          <h3 className="font-semibold text-slate-800 mb-4">Estadísticas de Feedback</h3>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            {Object.entries(feedback).map(([tipo, stats]) => (
              <div key={tipo} className="p-3 bg-slate-50 rounded-lg">
                <p className="text-sm font-medium capitalize text-slate-700">{tipo}</p>
                <div className="mt-1 text-xs text-slate-500 space-y-0.5">
                  <p>Confirmados: {stats.confirmados || 0}</p>
                  <p>Corregidos: {stats.corregidos || 0}</p>
                  <p>Eliminados: {stats.eliminados || 0}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
