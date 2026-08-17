import { Outlet, useLocation } from 'react-router-dom';
import Sidebar from './Sidebar';
import Topbar from './Topbar';

const titles = {
  '/': 'Panel Principal',
  '/dashboard': 'Dashboard Analítico',
  '/upload': 'Importar Fuentes',
  '/pipeline': 'Análisis de Texto',
  '/entidades': 'Gestión de Entidades',
  '/feedback': 'Retroalimentación',
  '/kb': 'Base de Conocimiento',
};

export default function Layout() {
  const loc = useLocation();
  const titulo = titles[loc.pathname] || 'HistoriData';
  return (
    <div className="flex min-h-screen bg-slate-50">
      <Sidebar />
      <div className="flex-1 ml-64">
        <Topbar titulo={titulo} />
        <main className="p-6">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
