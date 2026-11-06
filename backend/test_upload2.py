from fastapi.testclient import TestClient
from app.api.server import app
import io

client = TestClient(app)

# Test 1: Archivo vacío
print("Test 1: Archivo vacío")
files = {"file": ("empty.txt", "", "text/plain")}
resp = client.post("/api/upload", files=files)
print(f"  Status: {resp.status_code}, Body: {resp.json()}")

# Test 2: Archivo con contenido
print("\nTest 2: Archivo con contenido")
content = "linea1\nlinea2\nlinea3"
files = {"file": ("test.txt", content, "text/plain")}
resp = client.post("/api/upload", files=files)
print(f"  Status: {resp.status_code}, Body ID: {resp.json().get('id')}")

# Test 3: Archivo grande (5MB simulación)
print("\nTest 3: Archivo grande (~5MB)")
big_content = " ".join(["Lorem ipsum dolor sit amet, consectetur adipiscing elit. " for _ in range(200)])
files = {"file": ("large.txt", big_content, "text/plain")}
resp = client.post("/api/upload", files=files)
print(f"  Status: {resp.status_code}, Body ID: {resp.json().get('id')}")

# Test 4: Sin archivo
print("\nTest 4: Sin archivo")
resp = client.post("/api/upload", files={})
print(f"  Status: {resp.status_code}, Body: {resp.json()}")

print("\nTodos los tests completados")