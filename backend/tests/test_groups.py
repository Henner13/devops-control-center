import pytest

SERVER = {
    "name": "pc-laura",
    "hostname": "pc-laura",
    "ip_address": "10.0.0.20",
    "os_name": "ubuntu",
    "os_version": "26.04",
    "environment": "production",
}


@pytest.fixture
def group_id(client, auth):
    response = client.post(
        "/groups", json={"name": "Contabilidad"}, headers=auth("operator")
    )
    assert response.status_code == 201
    return response.json()["id"]


def create(client, auth, **changes):
    return client.post(
        "/servers", json={**SERVER, **changes}, headers=auth("operator")
    )


def test_por_defecto_es_servidor_sin_grupo(client, auth):
    body = create(client, auth).json()
    assert body["device_type"] == "server"
    assert body["group_id"] is None


def test_filtra_por_tipo_y_grupo(client, auth, group_id):
    create(client, auth, device_type="workstation", group_id=group_id)
    create(client, auth, name="web-01", hostname="web-01", ip_address="10.0.0.1")

    def names(query):
        response = client.get(f"/servers{query}", headers=auth("viewer"))
        return [s["name"] for s in response.json()]

    assert names("") == ["pc-laura", "web-01"]
    assert names("?device_type=workstation") == ["pc-laura"]
    assert names("?device_type=server") == ["web-01"]
    assert names(f"?group_id={group_id}") == ["pc-laura"]


def test_grupo_inexistente(client, auth):
    assert create(client, auth, group_id=999).status_code == 404


def test_quitar_del_grupo(client, auth, group_id):
    server_id = create(client, auth, group_id=group_id).json()["id"]
    response = client.put(
        f"/servers/{server_id}",
        json={"group_id": None},
        headers=auth("operator"),
    )
    assert response.json()["group_id"] is None


def test_borrar_grupo_conserva_los_equipos(client, auth, group_id):
    server_id = create(client, auth, group_id=group_id).json()["id"]
    url = f"/groups/{group_id}"
    assert client.delete(url, headers=auth("operator")).status_code == 403
    assert client.delete(url, headers=auth("administrator")).status_code == 200
    server = client.get(f"/servers/{server_id}", headers=auth("viewer")).json()
    assert server["group_id"] is None


def test_permisos_y_duplicados(client, auth, group_id):
    body = {"name": "Contabilidad"}
    assert client.post("/groups", json=body, headers=auth("viewer")).status_code == 403
    assert client.post("/groups", json=body, headers=auth("operator")).status_code == 409
    assert len(client.get("/groups", headers=auth("viewer")).json()) == 1