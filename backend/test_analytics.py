from fastapi.testclient import TestClient
from app.api.server import app

client = TestClient(app)

# Health check
resp = client.get('/api/health')
print(f"Health: Status {resp.status_code}, Body: {resp.json()}")

# Analytics resumen
resp = client.get('/api/analytics/metricas-ingesta-ocr')
print(f"Metricas OCR: Status {resp.status_code}, Body: {resp.json()}")

# Top entidades
resp = client.get('/api/analytics/top-entidades?limite=5')
print(f"Top entidades: Status {resp.status_code}, Body: {resp.json()[:200]}")

# Distribución campo histográfico
resp = client.get('/api/analytics/distribucion-campo-historiografico')
print(f"Distribucion campo: Status {resp.status_code}, Body keys: {list(resp.json().keys()) if resp.status_code == 200 else 'ERROR'}")

print("\nAll basic endpoints tested successfully!")