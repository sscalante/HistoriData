import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env file
load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

# Database (requerido: configurar en backend/.env)
DATABASE_URL = os.getenv("DATABASE_URL")

# Supabase (requerido: configurar en backend/.env)
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_ANON_KEY = os.getenv("SUPABASE_ANON_KEY")
SUPABASE_SERVICE_ROLE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY")

# JWT (requerido: configurar en backend/.env)
JWT_SECRET = os.getenv("JWT_SECRET")
JWT_ALGORITHM = "HS256"
JWT_EXPIRATION_MINUTES = 60 * 24 * 7  # 7 days

# CORS
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://localhost:4173").split(",")

# Project
PROJECT_NAME = "HistoriData"
VERSION = "0.4.0"

# Paths
DATA_PATH = BASE_DIR / "data"
UPLOAD_PATH = DATA_PATH / "uploads"
KB_PATH = DATA_PATH / "knowledge_base.json"
KB_MODULOS_PATH = DATA_PATH / "kb_modulos"
FEEDBACK_PATH = DATA_PATH / "feedback.json"
LOG_PATH = DATA_PATH / "app.log"

# Storage
STORAGE_BUCKET_FUENTES = "fuentes-primarias"