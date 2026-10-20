import { useEffect, useState } from 'react';
import { getAnalytics, getTopEntities } from '../api/client';
import StatsGrid from '../components/StatsGrid';
import { EntityPieChart } from '../components/Charts';
import { FileText, Database, Cpu, MessageSquare, Download, Layers, ScrollText } from 'lucide-react';
import { Link } from 'react-router-dom';

const cards = [
  { to: '/upload', icon: FileText, title: 'Importar fuentes', desc: 'Sube documentos (Word, PDF, texto, Markdown, PPTX, XLSX, HTML) para procesar', color: 'bg-blue-50 text-blue-600' },
  { to: '/pipeline', icon: Cpu, title: 'Análisis de texto', desc: 'Procesa texto directo y extrae entidades', color: 'bg-amber-50 text-amber-600' },
  { to: '/entidades', icon: Database, title: 'Explorar entidades', desc: 'Revisa y gestiona las entidades extraídas', color: 'bg-purple-50 text-purple-600' },
  { to: '/feedback', icon: MessageSquare, title: 'Retroalimentación', desc: 'Corrige y mejora la extracción del modelo', color: 'bg-green-50 text-green-600' },
  { to: '/exportar', icon: Download, title: 'Exportar datos', desc: 'Descarga documentos y proyectos completos con fichas y entidades', color: 'bg-rose-50 text-rose-600' },
  { to: '/modelos', icon: Layers, title: 'Modelos Curados', desc: 'Gestiona personas, cargos, fechas y otros catálogos curados', color: 'bg-indigo-50 text-indigo-600' },
  { to: '/fuentes-primarias', icon: ScrollText, title: 'Fuentes Primarias', desc: 'Registro y sistematización manual de fuentes históricas', color: 'bg-teal-50 text-teal-600' },
];

export default function Home() {
  const [analytics, setAnalytics] = useState(null);
  const [top, setTop] = useState([]);

  useEffect(() => {
    getAnalytics().then(setAnalytics).catch(() => {});
    getTopEntities().then(setTop).catch(() => {});
  }, []);

  const pieData = analytics ? Object.entries(analytics).filter(([k]) => !['total', 'documentos'].includes(k)).map(([name, value]) => ({ name, value: value || 0 })) : [];

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-slate-800">Bienvenido a HistoriData</h2>
        <p className="text-slate-500 mt-1">Sistematización y análisis de entidades en fuentes históricas</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {cards.map((c) => (
          <Link key={c.to} to={c.to} className="bg-white rounded-xl border border-slate-200 p-5 hover:shadow-md transition-shadow group">
            <div className={`w-10 h-10 rounded-lg ${c.color} flex items-center justify-center mb-3`}>
              <c.icon className="w-5 h-5" />
            </div>
            <h3 className="font-semibold text-slate-800 group-hover:text-amber-600 transition-colors">{c.title}</h3>
            <p className="text-sm text-slate-500 mt-1">{c.desc}</p>
          </Link>
        ))}
      </div>

      <StatsGrid data={analytics} />

      {pieData.length > 0 && (
        <div className="bg-white rounded-xl border border-slate-200 p-6">
          <h3 className="font-semibold text-slate-800 mb-4">Distribución de Entidades</h3>
          <EntityPieChart data={pieData} />
        </div>
      )}
    </div>
  );
}
