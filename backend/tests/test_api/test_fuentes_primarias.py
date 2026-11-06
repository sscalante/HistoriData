import pytest
from fastapi.testclient import TestClient


class TestFuentesPrimarias:
    def test_crear_fuente_primaria(self, client):
        response = client.post("/api/fuentes-primarias/", json={
            "titulo_original": "Acta de Independencia",
            "tipo_fuente": "documento_administrativo",
            "estado_registro": "borrador",
            "participantes": [],
            "fragmentos": [],
            "relaciones": [],
            "idiomas": ["es"],
            "fragmentos_destacados": [],
        })
        assert response.status_code == 201
        data = response.json()
        assert data["titulo_original"] == "Acta de Independencia"
        assert data["codigo_interno"].startswith("FP-")
        assert "id" in data

    def test_listar_fuentes_primarias(self, client):
        client.post("/api/fuentes-primarias/", json={
            "titulo_original": "Fuente Test",
            "tipo_fuente": "prensa",
            "estado_registro": "borrador",
            "participantes": [],
            "fragmentos": [],
            "relaciones": [],
            "idiomas": [],
            "fragmentos_destacados": [],
        })
        response = client.get("/api/fuentes-primarias/")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    def test_obtener_fuente_primaria(self, client):
        r = client.post("/api/fuentes-primarias/", json={
            "titulo_original": "Fuente Para Obtener",
            "tipo_fuente": "correspondencia",
            "estado_registro": "borrador",
            "participantes": [],
            "fragmentos": [],
            "relaciones": [],
            "idiomas": [],
            "fragmentos_destacados": [],
        })
        fid = r.json()["id"]
        response = client.get(f"/api/fuentes-primarias/{fid}")
        assert response.status_code == 200
        assert response.json()["id"] == fid

    def test_actualizar_fuente_primaria(self, client):
        r = client.post("/api/fuentes-primarias/", json={
            "titulo_original": "Original",
            "tipo_fuente": "prensa",
            "estado_registro": "borrador",
            "participantes": [],
            "fragmentos": [],
            "relaciones": [],
            "idiomas": [],
            "fragmentos_destacados": [],
        })
        fid = r.json()["id"]
        response = client.put(f"/api/fuentes-primarias/{fid}", json={
            "tipo_fuente": "prensa",
            "titulo_investigador": "Actualizado",
        })
        assert response.status_code == 200
        assert response.json()["titulo_investigador"] == "Actualizado"

    def test_eliminar_fuente_primaria(self, client):
        r = client.post("/api/fuentes-primarias/", json={
            "titulo_original": "Para Eliminar",
            "tipo_fuente": "otro",
            "estado_registro": "borrador",
            "participantes": [],
            "fragmentos": [],
            "relaciones": [],
            "idiomas": [],
            "fragmentos_destacados": [],
        })
        fid = r.json()["id"]
        response = client.delete(f"/api/fuentes-primarias/{fid}")
        assert response.status_code == 204

    def test_buscar_entidades_autocompletar(self, client):
        response = client.get("/api/fuentes-primarias/buscar/entidades?q=bolivar&tipo=persona")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    def test_buscar_fuentes_para_relacion(self, client):
        response = client.get("/api/fuentes-primarias/buscar/fuentes?q=acta")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    def test_agregar_fragmento(self, client):
        r = client.post("/api/fuentes-primarias/", json={
            "titulo_original": "Con Fragmento",
            "tipo_fuente": "prensa",
            "estado_registro": "borrador",
            "participantes": [],
            "fragmentos": [],
            "relaciones": [],
            "idiomas": [],
            "fragmentos_destacados": [],
        })
        fid = r.json()["id"]
        response = client.post(f"/api/fuentes-primarias/{fid}/fragmentos", json={
            "texto": "Fragmento de prueba",
            "tipo": "cita_textual",
            "localizacion": "folio 1",
            "temas": ["independencia"],
            "nota_investigador": "Nota",
            "adjunto_id": None,
        })
        assert response.status_code == 201
        assert response.json()["texto"] == "Fragmento de prueba"

    def test_codigo_interno_unico(self, client):
        client.post("/api/fuentes-primarias/", json={
            "titulo_original": "Fuente 1",
            "tipo_fuente": "prensa",
            "estado_registro": "borrador",
            "participantes": [],
            "fragmentos": [],
            "relaciones": [],
            "idiomas": [],
            "fragmentos_destacados": [],
        })
        r2 = client.post("/api/fuentes-primarias/", json={
            "titulo_original": "Fuente 2",
            "tipo_fuente": "prensa",
            "estado_registro": "borrador",
            "participantes": [],
            "fragmentos": [],
            "relaciones": [],
            "idiomas": [],
            "fragmentos_destacados": [],
        })
        codigo1 = client.get(f"/api/fuentes-primarias/1").json()["codigo_interno"]
        codigo2 = r2.json()["codigo_interno"]
        assert codigo1 != codigo2


class TestAuthRequerido:
    def test_endpoints_requieren_auth(self, client):
        """Verifica que sin override de auth los endpoints devuelven 401."""
        from app.api.server import app
        from app.api.deps import get_current_user_id

        app.dependency_overrides.clear()

        with TestClient(app) as c:
            response = c.get("/api/proyectos/")
            assert response.status_code == 401

            response = c.post("/api/proyectos/", json={"nombre": "X"})
            assert response.status_code == 401

            response = c.get("/api/fuentes-primarias/")
            assert response.status_code == 401

        app.dependency_overrides[get_current_user_id] = (
            lambda: "test-user-00000000-0000-0000-0000-000000000000"
        )
