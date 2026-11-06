# HistoriData

Sistema de análisis y sistematización de entidades en fuentes históricas. Extrae personas, lugares, instituciones, eventos, fechas, cargos y conceptos de documentos (PDF, DOCX, TXT, Markdown, PPTX, XLSX, HTML) usando un pipeline NLP híbrido (spaCy + 15 estrategias rule-based).

## Arquitectura

- **Backend**: FastAPI + SQLAlchemy + SQLite (local) / PostgreSQL (producción)
- **Frontend**: React 18 + Vite + TailwindCSS + Recharts + D3
- **NLP**: spaCy (es_core_news_sm) + estrategias históricas custom
- **OCR**: Tesseract (opcional, para PDF escaneados)
- **Base de conocimiento**: Módulos JSON temáticos (ej. Independencia Latinoamericana)
- **Auth/Storage**: Supabase (Auth + PostgreSQL + Storage)

## Requisitos

- Python 3.11+
- Node.js 18+
- Tesseract OCR (opcional): `winget install UB-Mannheim.TesseractOCR` (Windows) o `brew install tesseract` (macOS)
- Docker (opcional, para deploy)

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

### Opción 3: Docker Compose (con Supabase)

```bash
docker-compose up --build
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
| `GET /api/fuentes-primarias` | Listar fuentes primarias (auth required) |
| `POST /api/fuentes-primarias` | Crear fuente primaria (auth required) |
| `GET /api/fuentes-primarias/{id}` | Obtener fuente primaria (auth required) |
| `PUT /api/fuentes-primarias/{id}` | Actualizar fuente primaria (auth required) |
| `DELETE /api/fuentes-primarias/{id}` | Eliminar fuente primaria (auth required) |
| `POST /api/fuentes-primarias/{id}/adjuntos` | Subir adjunto a Supabase Storage (auth required) |

## Estructura del Proyecto

```
HistoriData/
├── backend/
│   ├── app/
│   │   ├── api/           # Endpoints FastAPI
│   │   ├── models/        # Modelos SQLAlchemy
│   │   ├── nlp/           # Pipeline NLP (estrategias, validador, fusionador)
│   │   ├── pipeline/      # Orquestador de procesamiento
│   │   └── services/      # Servicios (PDF, DOCX, OCR, MarkItDown, Supabase Storage)
│   ├── data/
│   │   ├── uploads/       # Archivos subidos (local dev)
│   │   └── kb_modulos/    # Módulos KB (JSON)
│   ├── database/          # SQLite DB (local)
│   ├── alembic/           # Migraciones BD
│   └── tests/             # Tests pytest
├── frontend/
│   ├── src/
│   │   ├── components/    # Componentes React (gráficos, tablas, red, auth)
│   │   ├── pages/         # Páginas (Dashboard, Upload, Pipeline, FuentesPrimarias, Login, Register)
│   │   ├── context/       # React Context (Document, App, Auth)
│   │   ├── lib/           # Supabase client
│   │   └── api/           # Cliente Axios
│   └── public/
├── migrate_to_supabase.py      # Script migración SQLite → Supabase
├── upload_to_storage.py        # Script subida archivos a Supabase Storage
├── docker-compose.yml          # Docker Compose para desarrollo
├── backend/Dockerfile          # Backend container
├── frontend/Dockerfile         # Frontend container
└── frontend/nginx.conf         # Nginx config para SPA + proxy API
```

## Flujo de Trabajo Típico

1. **Importar** (`/upload`): Arrastrar documentos → Subir → Procesar → Revisar entidades
2. **Corregir** (`/feedback`): Confirmar/corregir/eliminar entidades de baja confianza
3. **Explorar** (`/entidades`): Filtrar, buscar, exportar CSV, promover a catálogo
4. **Analizar** (`/dashboard`): Gráficos, red de co-ocurrencia, timeline
5. **Gestionar catálogo** (`/modelos`): CRUD de personas, cargos, lugares, etc.
6. **Exportar** (`/exportar`): JSON/CSV/Neo4j por documento o proyecto
7. **Fuentes Primarias** (`/fuentes-primarias`): Registro manual de 5 pestañas (auth required)

## Variables de Entorno (Producción)

Crear `.env` en `backend/`:

```env
DATABASE_URL=postgresql://postgres:password@db.xxx.supabase.co:5432/postgres
SUPABASE_URL=https://xxx.supabase.co
SUPABASE_ANON_KEY=xxx
SUPABASE_SERVICE_ROLE_KEY=xxx
JWT_SECRET=clave-secreta-muy-larga
CORS_ORIGINS=https://tu-frontend.vercel.app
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

## Producción con Supabase + Railway + Vercel

### 1. Supabase Setup
1. Crear proyecto en [supabase.com](https://supabase.com)
2. Obtener: Project URL, Anon Key, Service Role Key, Database Password
3. En Supabase SQL Editor, ejecutar migración `backend/alembic/versions/001_initial_schema_supabase.py`
4. Crear bucket Storage `fuentes-primarias` (privado) con políticas RLS
5. Habilitar Auth (Email/Password + OAuth Google/GitHub)

### 2. Migración de datos (opcional)
```bash
cd backend
.venv\Scripts\python ../migrate_to_supabase.py
python ../upload_to_storage.py
```

### 3. Deploy Backend → Railway
```bash
# Conectar repo GitHub en Railway
# Variables de entorno en Railway Dashboard:
DATABASE_URL=postgresql://postgres:password@db.xxx.supabase.co:5432/postgres
SUPABASE_URL=https://xxx.supabase.co
SUPABASE_ANON_KEY=xxx
SUPABASE_SERVICE_ROLE_KEY=xxx
JWT_SECRET=clave-secreta-muy-larga
CORS_ORIGINS=https://tu-frontend.vercel.app
```

### 4. Deploy Frontend → Vercel
```bash
# Conectar repo GitHub en Vercel
# Build Command: npm run build
# Output Directory: dist
# Variables de entorno:
VITE_API_URL=https://tu-backend.railway.app
VITE_SUPABASE_URL=https://xxx.supabase.co
VITE_SUPABASE_ANON_KEY=xxx
```

### 5. DNS + SSL
- Dominio personalizado → CNAME a Vercel/Railway
- SSL automático

## Estructura de Migración Alembic

La migración inicial para Supabase está en:
`backend/alembic/versions/001_initial_schema_supabase.py`

Incluye:
- Todas las tablas existentes (personas, lugares, instituciones, etc.)
- Nuevas tablas `fuentes_primarias`, `fragmentos_fuente`, tablas de asociación
- Enums nativos de PostgreSQL
- Índices para rendimiento
- Columnas `user_id` (UUID) para RLS
- Comentarios con políticas RLS de ejemplo

## Tests

```bash
cd backend
.venv\Scripts\python -m pytest tests/ -v
```

## Licencia

MIT