from fastapi.testclient import TestClient
from app.api.server import app
import io

client = TestClient(app)

# Test upload con un archivo pequeño
files = {"file": ("test.txt", "contenido de prueba del documento", "text/plain")}
resp = client.post("/api/upload", files=files)
print(f"Status: {resp.status_code}")
print(f"Body: {resp.json()}")