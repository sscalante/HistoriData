import { NavLink, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { ScrollText, LayoutDashboard, Upload, Cpu, Database, MessageSquare, Layers, GitMerge, FileStack, Download, X, Layers3, FileText, LogOut, User } from 'lucide-react';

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
  const { user, signOut } = useAuth();
  const navigate = useNavigate();

  const handleSignOut = async () => {
    await signOut();
    navigate('/login');
  };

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
        {user && (
          <div className="p-4 border-t border-slate-700">
            <div className="flex items-center gap-3 mb-3">
              <div className="w-8 h-8 rounded-full bg-amber-500 flex items-center justify-center">
                <User className="w-4 h-4" />
              </div>
              <div className="flex-1 min-w-0">
                <p className="text-sm font-medium truncate">{user.email}</p>
                <p className="text-xs text-slate-400 truncate">{user.id.slice(0, 8)}...</p>
              </div>
            </div>
            <button
              onClick={handleSignOut}
              className="w-full flex items-center gap-2 px-3 py-2 text-slate-300 hover:text-white hover:bg-slate-800 rounded-lg text-sm transition-colors"
            >
              <LogOut className="w-4 h-4" />
              Cerrar sesión
            </button>
          </div>
        )}
        <div className="p-4 border-t border-slate-700 text-xs text-slate-500">
          v0.5 &middot; Análisis de Fuentes
        </div>
      </aside>
    </>
  );
}
