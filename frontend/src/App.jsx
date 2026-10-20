import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { AppProvider } from './context/AppContext';
import { DocumentProvider } from './context/DocumentContext';
import Layout from './components/Layout';
import Home from './pages/Home';
import Dashboard from './pages/Dashboard';
import Upload from './pages/Upload';
import Pipeline from './pages/Pipeline';
import Entities from './pages/Entities';
import Feedback from './pages/Feedback';
import KBModules from './pages/KBModules';
import Relaciones from './pages/Relaciones';
import Crud from './pages/Crud';
import Exportar from './pages/Exportar';
import Modelos from './pages/Modelos';
import FuentesPrimarias from './pages/FuentesPrimarias';
export default function App() {
  return (
    <BrowserRouter>
      <AppProvider>
        <DocumentProvider>
          <Routes>
            <Route element={<Layout />}>
              <Route path="/" element={<Home />} />
              <Route path="/dashboard" element={<Dashboard />} />
              <Route path="/upload" element={<Upload />} />
              <Route path="/pipeline" element={<Pipeline />} />
              <Route path="/entidades" element={<Entities />} />
              <Route path="/relaciones" element={<Relaciones />} />
              <Route path="/feedback" element={<Feedback />} />
              <Route path="/kb" element={<KBModules />} />
              <Route path="/crud" element={<Crud />} />
              <Route path="/exportar" element={<Exportar />} />
              <Route path="/modelos" element={<Modelos />} />
              <Route path="/fuentes-primarias" element={<FuentesPrimarias />} />
            </Route>
          </Routes>
        </DocumentProvider>
      </AppProvider>
    </BrowserRouter>
  );
}
