import { useState } from 'react';
import { Outlet, useLocation } from 'react-router-dom';
import Sidebar from './Sidebar';
import Topbar from './Topbar';

const titles = {
  '/': 'Panel Principal',
  '/dashboard': 'Dashboard Analítico',
  '/upload': 'Importar Fuentes',
  '/pipeline': 'Análisis de Texto',
  '/entidades': 'Gestión de Entidades',
  '/relaciones': 'Relaciones Extraídas',
  '/feedback': 'Retroalimentación',
  '/kb': 'Base de Conocimiento',
  '/crud': 'Gestión de Registros',
};

export default function Layout() {
  const loc = useLocation();
  const titulo = titles[loc.pathname] || 'HistoriData';
  const [sidebarOpen, setSidebarOpen] = useState(false);

  return (
    <div className="flex min-h-screen bg-slate-50">
      <Sidebar open={sidebarOpen} onClose={() => setSidebarOpen(false)} />
      <div className="flex-1 sm:ml-64">
        <Topbar titulo={titulo} onToggleSidebar={() => setSidebarOpen(!sidebarOpen)} />
        <main className="p-4 sm:p-6">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
