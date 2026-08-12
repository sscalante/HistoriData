import { Users, MapPin, Building2, Calendar, Swords, Briefcase, Lightbulb, FileText } from 'lucide-react';

const iconMap = {
  persona: Users, lugar: MapPin, institucion: Building2, fecha: Calendar, evento: Swords, cargo: Briefcase, concepto: Lightbulb,
};

const colorMap = {
  persona: 'bg-blue-50 text-blue-600 border-blue-200',
  lugar: 'bg-green-50 text-green-600 border-green-200',
  institucion: 'bg-purple-50 text-purple-600 border-purple-200',
  evento: 'bg-orange-50 text-orange-600 border-orange-200',
  fecha: 'bg-cyan-50 text-cyan-600 border-cyan-200',
  cargo: 'bg-pink-50 text-pink-600 border-pink-200',
  concepto: 'bg-yellow-50 text-yellow-600 border-yellow-200',
};

export default function StatsGrid({ data }) {
  if (!data) return null;
  const items = Object.entries(data).filter(([k]) => k !== 'total' && k !== 'documentos').map(([tipo, count]) => ({ tipo, count: count || 0 }));
  const total = data.total || items.reduce((a, i) => a + i.count, 0);
  const docs = data.documentos || 0;

  return (
    <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-5 gap-4">
      <div className="bg-white rounded-xl border border-slate-200 p-4 flex items-center gap-3">
        <div className="p-2.5 rounded-lg bg-slate-100 text-slate-600">
          <FileText className="w-5 h-5" />
        </div>
        <div>
          <p className="text-2xl font-bold text-slate-800">{docs}</p>
          <p className="text-xs text-slate-500">Documentos</p>
        </div>
      </div>
      {items.map(({ tipo, count }) => {
        const Icon = iconMap[tipo] || FileText;
        const color = colorMap[tipo] || 'bg-slate-50 text-slate-600 border-slate-200';
        return (
          <div key={tipo} className="bg-white rounded-xl border border-slate-200 p-4">
            <div className="flex items-center gap-3">
              <div className={`p-2 rounded-lg ${color}`}>
                <Icon className="w-5 h-5" />
              </div>
              <div>
                <p className="text-2xl font-bold text-slate-800">{count}</p>
                <p className="text-xs text-slate-500 capitalize">{tipo}</p>
              </div>
            </div>
            <div className="mt-2 w-full h-1 bg-slate-100 rounded-full overflow-hidden">
              <div className="h-full bg-amber-500 rounded-full" style={{ width: `${total ? (count / total) * 100 : 0}%` }} />
            </div>
          </div>
        );
      })}
    </div>
  );
}
