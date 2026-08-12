import { useEffect, useState } from 'react';
import { getAnalytics, getTopEntities, getFeedbackStats } from '../api/client';
import StatsGrid from '../components/StatsGrid';
import { EntityBarChart, EntityPieChart } from '../components/Charts';

export default function Dashboard() {
  const [analytics, setAnalytics] = useState(null);
  const [top, setTop] = useState([]);
  const [feedback, setFeedback] = useState(null);

  useEffect(() => {
    getAnalytics().then(setAnalytics).catch(() => {});
    getTopEntities().then(setTop).catch(() => {});
    getFeedbackStats().then(setFeedback).catch(() => {});
  }, []);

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
      {feedback && (
        <div className="bg-white rounded-xl border border-slate-200 p-6">
          <h3 className="font-semibold text-slate-800 mb-4">Estadísticas de Feedback</h3>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            {Object.entries(feedback).map(([tipo, stats]) => (
              <div key={tipo} className="p-3 bg-slate-50 rounded-lg">
                <p className="text-sm font-medium capitalize text-slate-700">{tipo}</p>
                <div className="mt-1 text-xs text-slate-500 space-y-0.5">
                  <p>✓ Confirmados: {stats.confirmados || 0}</p>
                  <p>✎ Corregidos: {stats.corregidos || 0}</p>
                  <p>✗ Eliminados: {stats.eliminados || 0}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
