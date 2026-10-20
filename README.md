# HistoriData

Sistema de análisis y sistematización de entidades en fuentes históricas. Extrae personas, lugares, instituciones, eventos, fechas, cargos y conceptos de documentos (PDF, DOCX, TXT, Markdown, PPTX, XLSX, HTML) usando un pipeline NLP híbrido (spaCy + 15 estrategias rule-based).

## Arquitectura

- **Backend**: FastAPI + SQLAlchemy + SQLite (local) / PostgreSQL (producción)
- **Frontend**: React 18 + Vite + TailwindCSS + Recharts + D3
- **NLP**: spaCy (es_core_news_sm) + estrategias históricas custom
- **OCR**: Tesseract (opcional, para PDF escaneados)
- **Base de conocimiento**: Módulos JSON temáticos (ej. Independencia Latinoamericana)

## Requisitos

- Python 3.11+
- Node.js 18+
- Tesseract OCR (opcional): `winget install UB-Mannheim.TesseractOCR` (Windows) o `brew install tesseract` (macOS)

## Instalación Local

### Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # Linux/macOS
pip install -r requirements.txt
python -m spacy download es_core_news_sm
```

### Frontend

```bash
cd frontend
npm install
```

## Ejecución

### Opción 1: Script de inicio (Windows)

```powershell
.\start.ps1
```

Inicia backend en `http://localhost:8000` y frontend en `http://localhost:5173`.

### Opción 2: Manual

**Terminal 1 - Backend:**
```bash
cd backend
.venv\Scripts\activate
uvicorn app.api.server:app --reload --port 8000
```

**Terminal 2 - Frontend:**
```bash
cd frontend
npm run dev
```

## Endpoints Principales

| Endpoint | Descripción |
|----------|-------------|
| `GET /api/health` | Health check |
| `POST /api/upload` | Subir documento (multipart/form-data) |
| `POST /api/procesar/{id}` | Procesar documento subido |
| `POST /api/procesar-texto/` | Procesar texto directo (`{"texto": "..."}`) |
| `GET /api/analytics/resumen` | Estadísticas de entidades |
| `GET /api/analytics/top-entities` | Top entidades por frecuencia |
| `GET /api/analytics/cooccurrence?tipo=personas` | Red de co-ocurrencia |
| `GET /api/analytics/timeline` | Línea temporal de fechas |
| `GET /api/entidades-extraidas` | Listar entidades extraídas (paginado) |
| `POST /api/entidades-extraidas/promover-lote` | Promover a catálogo curado |
| `GET /api/kb/modulos` | Módulos de base de conocimiento |
| `POST /api/kb/modulos/{nombre}` | Activar módulo KB |
| `GET /api/feedback/stats` | Estadísticas de feedback |

## Estructura del Proyecto

```
HistoriData/
├── backend/
│   ├── app/
│   │   ├── api/           # Endpoints FastAPI
│   │   ├── models/        # Modelos SQLAlchemy
│   │   ├── nlp/           # Pipeline NLP (estrategias, validador, fusionador)
│   │   ├── pipeline/      # Orquestador de procesamiento
│   │   └── services/      # Servicios (PDF, DOCX, OCR, MarkItDown)
│   ├── data/
│   │   ├── uploads/       # Archivos subidos
│   │   └── kb_modulos/    # Módulos KB (JSON)
│   ├── database/          # SQLite DB
│   └── tests/             # Tests pytest
└── frontend/
    ├── src/
    │   ├── components/    # Componentes React (gráficos, tablas, red)
    │   ├── pages/         # Páginas (Dashboard, Upload, Pipeline, etc.)
    │   ├── context/       # React Context (Document, App)
    │   └── api/           # Cliente Axios
    └── public/
```

## Flujo de Trabajo Típico

1. **Importar** (`/upload`): Arrastrar documentos → Subir → Procesar → Revisar entidades
2. **Corregir** (`/feedback`): Confirmar/corregir/eliminar entidades de baja confianza
3. **Explorar** (`/entidades`): Filtrar, buscar, exportar CSV, promover a catálogo
4. **Analizar** (`/dashboard`): Gráficos, red de co-ocurrencia, timeline
5. **Gestionar catálogo** (`/modelos`): CRUD de personas, cargos, lugares, etc.
6. **Exportar** (`/exportar`): JSON/CSV/Neo4j por documento o proyecto

## Variables de Entorno (Producción)

Crear `.env` en `backend/`:

```env
DATABASE_URL=postgresql://user:pass@host:5432/db
SUPABASE_URL=https://xxx.supabase.co
SUPABASE_ANON_KEY=xxx
SUPABASE_SERVICE_ROLE_KEY=xxx
JWT_SECRET=xxx
```

Y en `frontend/`:

```env
VITE_API_URL=https://api.tudominio.com
VITE_SUPABASE_URL=https://xxx.supabase.co
VITE_SUPABASE_ANON_KEY=xxx
```

## Tests

```bash
cd backend
.venv\Scripts\python -m pytest tests/ -v
```

## Producción (Supabase + Vercel/Railway)

1. Crear proyecto en Supabase → obtener credenciales
2. Ejecutar migraciones Alembic en Supabase SQL Editor
3. Configurar Auth + RLS policies en Supabase
4. Bucket `documents` en Supabase Storage (privado)
5. Deploy backend en Railway/Render (Docker)
6. Deploy frontend en Vercel (`npm run build`)

## Licencia

MIT