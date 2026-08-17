import pytest


class TestHealthCheck:
    def test_health(self, client):
        response = client.get("/api/health")
        assert response.status_code == 200
        assert response.json()["status"] == "ok"


class TestProyectos:
    def test_crear_proyecto(self, client):
        response = client.post("/api/proyectos/", json={
            "nombre": "Independencia",
            "descripcion": "Periodo 1810-1830"
        })
        assert response.status_code == 200
        data = response.json()
        assert data["nombre"] == "Independencia"
        assert "id" in data

    def test_listar_proyectos(self, client):
        client.post("/api/proyectos/", json={"nombre": "Test"})
        response = client.get("/api/proyectos/")
        assert response.status_code == 200
        assert isinstance(response.json(), list)

    def test_obtener_proyecto(self, client):
        r = client.post("/api/proyectos/", json={"nombre": "Test2"})
        pid = r.json()["id"]
        response = client.get(f"/api/proyectos/{pid}")
        assert response.status_code == 200
        assert response.json()["nombre"] == "Test2"

    def test_obtener_proyecto_no_existe(self, client):
        response = client.get("/api/proyectos/9999")
        assert response.status_code == 404


class TestDocumentos:
    def test_crear_documento(self, client):
        response = client.post("/api/documentos/", json={
            "nombre": "Acta de Independencia",
            "contenido_texto": "Texto del documento",
        })
        assert response.status_code == 201
        assert response.json()["nombre"] == "Acta de Independencia"

    def test_listar_documentos(self, client):
        response = client.get("/api/documentos/")
        assert response.status_code == 200
        assert isinstance(response.json(), list)


class TestEntidadesExtraidas:
    def test_listar_entidades_vacio(self, client):
        response = client.get("/api/entidades-extraidas")
        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        assert isinstance(data["items"], list)


class TestImportacion:
    def test_procesar_texto(self, client):
        response = client.post("/api/procesar-texto/", json={
            "texto": "Simon Bolivar cruzo los Andes en 1819"
        })
        assert response.status_code == 200
        data = response.json()
        assert "entidades" in data
        assert len(data["entidades"]) > 0

    def test_procesar_texto_vacio(self, client):
        response = client.post("/api/procesar-texto/", json={
            "texto": "   "
        })
        assert response.status_code == 400


class TestKB:
    def test_info_kb(self, client):
        response = client.get("/api/kb/info")
        assert response.status_code == 200
        data = response.json()
        assert "tratamientos" in data

    def test_listar_modulos(self, client):
        response = client.get("/api/kb/modulos")
        assert response.status_code == 200
        assert isinstance(response.json(), list)
