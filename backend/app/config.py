from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DATABASE = BASE_DIR / "database" / "historiografia.db"
DATA_PATH = BASE_DIR / "data"
KB_PATH = DATA_PATH / "knowledge_base.json"
KB_MODULOS_PATH = DATA_PATH / "kb_modulos"
FEEDBACK_PATH = DATA_PATH / "feedback.json"
LOG_PATH = DATA_PATH / "app.log"

PROJECT_NAME = "HistoriData"
VERSION = "0.3"
