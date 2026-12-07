import pytest
import time

SERVER = {
    "name": "web-01",
    "hostname": "web-01",
    "ip_address": "10.0.0.1",
    "ssh_port": 2201,
    "os_name": "ubuntu",
    "os_version": "24.04",
    "environment": "development",
}


@pytest.fixture
def server_id(client, auth):
    response = client.post("/servers", json=SERVER, headers=auth("operator"))
    assert response.status_code == 201
    return response.json()["id"]


def test_viewer_no_puede_crear(client, auth):
    response = client.post("/servers", json=SERVER, headers=auth("viewer"))
    assert response.status_code == 403


def test_no_se_repite_la_ip(client, auth, server_id):
    otro = {**SERVER, "hostname": "web-02"}
    response = client.post("/servers", json=otro, headers=auth("operator"))
    assert response.status_code == 409

def test_no_se_repite_ip_y_puerto(client, auth, server_id):
    otro = {**SERVER, "hostname": "web-02", "ssh_port": 2202}
    response = client.post("/servers", json=otro, headers=auth("operator"))
    assert response.status_code == 201
    assert response.json()["ssh_port"] == 2202

@pytest.mark.parametrize("field", [
    "name", "hostname", "ip_address", "os_name",
    "os_version", "environment", "status", "ssh_port",
])
def test_null_devuelve_422(client, auth, server_id, field):
    response = client.put(
        f"/servers/{server_id}",
        json={field: None},
        headers=auth("operator"),
    )
    assert response.status_code == 422


def test_actualizacion_parcial(client, auth, server_id):
    response = client.put(
        f"/servers/{server_id}",
        json={"status": "online", "description": None},
        headers=auth("operator"),
    )
    assert response.status_code == 200
    assert response.json()["status"] == "online"
    assert response.json()["name"] == "web-01"


def test_solo_admin_borra(client, auth, server_id):
    url = f"/servers/{server_id}"
    assert client.delete(url, headers=auth("operator")).status_code == 403
    assert client.delete(url, headers=auth("administrator")).status_code == 200
    assert client.get(url, headers=auth("viewer")).status_code == 404


def test_actualizar_a_un_puerto_ocupado(client, auth, server_id):
    otro = {**SERVER, "hostname": "web-02", "ssh_port": 2202}
    segundo = client.post("/servers", json=otro, headers=auth("operator"))
    response = client.put(
        f"/servers/{segundo.json()['id']}",
        json={"ssh_port": 2201},
        headers=auth("operator"),
    )
    assert response.status_code == 409


def test_check_actualiza_estado(client, auth, server_id, monkeypatch):
    monkeypatch.setattr(
        "app.services.server_service.check_server",
        lambda server: "online"
    )
    response = client.post(
        f"/servers/{server_id}/check",
        headers=auth("operator"),
    )
    assert response.status_code == 200
    assert response.json()["status"] == "online"

    response = client.get(
        f"/servers/{server_id}",
        headers=auth("viewer"),
    )
    assert response.json()["status"] == "online"


def test_viewer_no_puede_comprobar(client, auth, server_id):
    response = client.post(
        f"/servers/{server_id}/check",
        headers=auth("viewer"),
    )
    assert response.status_code == 403


def test_check_all_actualiza_todos(client, auth, server_id, monkeypatch):
    monkeypatch.setattr(
        "app.services.server_service.check_server",
        lambda server: "online"
    )
    otro = {**SERVER, "hostname": "web-02", "ssh_port": 2202}
    client.post("/servers", json=otro, headers=auth("operator"))

    response = client.post(
        "/servers/check-all",
        headers=auth("operator"),
    )
    assert response.status_code == 200
    estados = [s["status"] for s in response.json()]
    assert estados == ["online", "online"]


def test_check_all_es_concurrente(client, auth, server_id, monkeypatch):
    def lenta(server):
        time.sleep(0.5)
        return "online"

    monkeypatch.setattr(
        "app.services.server_service.check_server", lenta
    )
    for puerto in range(2202, 2208):
        otro = {**SERVER, "hostname": f"web-{puerto}", "ssh_port": puerto}
        client.post("/servers", json=otro, headers=auth("operator"))

    inicio = time.monotonic()
    response = client.post("/servers/check-all", headers=auth("operator"))
    duracion = time.monotonic() - inicio

    assert response.status_code == 200
    assert duracion < 1.5
