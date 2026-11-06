import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env file
load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

# Database
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:3103954786SS@db.npudgiogojipdhrutfnb.supabase.co:5432/postgres"
)

# Supabase
SUPABASE_URL = os.getenv("SUPABASE_URL", "https://npudgiogojipdhrutfnb.supabase.co")
SUPABASE_ANON_KEY = os.getenv(
    "SUPABASE_ANON_KEY",
    "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Im5wdWRnaW9nb2ppcGRocnV0Zm5iIiwicm9sZSI6ImFub24iLCJpYXQiOjE3OTI0NjY1ODMsImV4cCI6MjEwODA0MjU4M30.q-ltsJDIEzV9SdJwtCCctOoq85B-6I-2XTvLUA_ItPM"
)
SUPABASE_SERVICE_ROLE_KEY = os.getenv(
    "SUPABASE_SERVICE_ROLE_KEY",
    "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Im5wdWRnaW9nb2ppcGRocnV0Zm5iIiwicm9sZSI6InNlcnZpY2Vfcm9sZSIsImlhdCI6MTc5MjQ2NjU4MywiZXhwIjoyMTA4MDQyNTgzfQ.1-ZsI0hgZtRNymYJXmbcz2-D8v8JT5xi_ROCSrkyb4E"
)

# JWT
JWT_SECRET = os.getenv("JWT_SECRET", "your-super-secret-jwt-key-change-in-production")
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