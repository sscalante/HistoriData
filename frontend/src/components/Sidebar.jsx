import { NavLink } from 'react-router-dom';
import { ScrollText, LayoutDashboard, Upload, Cpu, Database, MessageSquare, Layers, GitMerge, FileStack, Download, X, Layers3, FileText } from 'lucide-react';

const links = [
  { to: '/', label: 'Inicio', icon: LayoutDashboard },
  { to: '/dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { to: '/upload', label: 'Importar', icon: Upload },
  { to: '/pipeline', label: 'Análisis', icon: Cpu },
  { to: '/entidades', label: 'Entidades', icon: Database },
  { to: '/relaciones', label: 'Relaciones', icon: GitMerge },
  { to: '/feedback', label: 'Feedback', icon: MessageSquare },
  { to: '/kb', label: 'Base Conocimiento', icon: Layers },
  { to: '/crud', label: 'Registros', icon: FileStack },
  { to: '/modelos', label: 'Modelos', icon: Layers3 },
  { to: '/fuentes-primarias', label: 'Fuentes Primarias', icon: FileText },
  { to: '/exportar', label: 'Exportar', icon: Download },
];

export default function Sidebar({ open, onClose }) {
  return (
    <>
      {open && (
        <div
          className="fixed inset-0 bg-black/50 z-40 sm:hidden"
          onClick={onClose}
        />
      )}
      <aside
        className={`
          fixed left-0 top-0 z-50 h-screen w-64 bg-slate-900 text-white flex flex-col
          transition-transform duration-200
          ${open ? 'translate-x-0' : '-translate-x-full'}
          sm:translate-x-0 sm:z-40
        `}
      >
        <div className="p-4 border-b border-slate-700 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <ScrollText className="w-6 h-6 text-amber-400" />
            <span className="font-bold text-lg">HistoriData</span>
          </div>
          <button onClick={onClose} className="p-1 rounded hover:bg-slate-700 sm:hidden">
            <X className="w-4 h-4" />
          </button>
        </div>
        <nav className="flex-1 p-2 space-y-1">
          {links.map((l) => (
            <NavLink
              key={l.to}
              to={l.to}
              end={l.to === '/'}
              onClick={onClose}
              className={({ isActive }) =>
                `flex items-center gap-3 px-3 py-2 rounded-lg text-sm transition-colors ${
                  isActive ? 'bg-slate-700 text-amber-400' : 'text-slate-300 hover:bg-slate-800 hover:text-white'
                }`
              }
            >
              <l.icon className="w-4 h-4" />
              {l.label}
            </NavLink>
          ))}
        </nav>
        <div className="p-4 border-t border-slate-700 text-xs text-slate-500">
          v0.5 &middot; Análisis de Fuentes
        </div>
      </aside>
    </>
  );
}
