from fastapi.testclient import TestClient


class TestCrudEndpoints:
    def test_personas_crud(self, client):
        # CREATE
        r = client.post("/api/personas/", json={
            "nombre": "Simón", "apellido": "Bolívar",
            "nacionalidad": "Venezuela",
        })
        assert r.status_code == 201
        pid = r.json()["id"]

        # READ one
        r = client.get(f"/api/personas/{pid}")
        assert r.status_code == 200
        assert r.json()["nombre"] == "Simón"

        # READ list
        r = client.get("/api/personas/")
        assert r.status_code == 200
        assert isinstance(r.json(), list)

        # UPDATE
        r = client.put(f"/api/personas/{pid}", json={
            "nombre": "Simón", "apellido": "Bolívar Palacios",
            "nacionalidad": "Venezuela",
        })
        assert r.status_code == 200
        assert r.json()["apellido"] == "Bolívar Palacios"

        # DELETE
        r = client.delete(f"/api/personas/{pid}")
        assert r.status_code == 204

    def test_lugares_crud(self, client):
        r = client.post("/api/lugares/", json={
            "nombre": "Caracas", "pais": "Venezuela",
        })
        assert r.status_code == 201
        lid = r.json()["id"]

        r = client.get(f"/api/lugares/{lid}")
        assert r.status_code == 200

        r = client.delete(f"/api/lugares/{lid}")
        assert r.status_code == 204

    def test_instituciones_crud(self, client):
        r = client.post("/api/instituciones/", json={
            "nombre": "Congreso de Angostura",
        })
        assert r.status_code == 201
        iid = r.json()["id"]

        r = client.get(f"/api/instituciones/{iid}")
        assert r.status_code == 200

        r = client.delete(f"/api/instituciones/{iid}")
        assert r.status_code == 204


class TestImportacion:
    def test_health(self, client):
        r = client.get("/api/health")
        assert r.status_code == 200
        assert r.json()["status"] == "ok"

    def test_kb_info(self, client):
        r = client.get("/api/kb/info")
        assert r.status_code == 200
        data = r.json()
        assert "tratamientos" in data

    def test_kb_modulos(self, client):
        r = client.get("/api/kb/modulos")
        assert r.status_code == 200
        assert isinstance(r.json(), list)

    def test_lotes(self, client):
        r = client.get("/api/lotes")
        assert r.status_code == 200
        assert isinstance(r.json(), list)
