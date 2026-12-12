import pytest

SERVER = {
    "name": "web-01",
    "hostname": "web-01",
    "ip_address": "10.0.0.1",
    "os_name": "Ubuntu",
    "os_version": "24.04",
    "environment": "development",
}
INSTALL = {"action": "install_package", "package": "htop"}


@pytest.fixture
def commands(monkeypatch):
    sent = []

    def fake(server, command):
        sent.append(command)
        return 0, "ok"

    monkeypatch.setattr("app.services.action_service.run_ssh", fake)
    return sent


def create_server(client, auth, **changes):
    response = client.post(
        "/servers", json={**SERVER, **changes}, headers=auth("operator")
    )
    return f"/servers/{response.json()['id']}/actions"


def test_instala_y_registra(client, auth, commands):
    url = create_server(client, auth)
    response = client.post(url, json=INSTALL, headers=auth("operator"))
    assert response.status_code == 202
    log = client.get(url, headers=auth("operator")).json()[0]
    assert log["status"] == "success"
    assert log["output"] == "ok"
    assert commands[0].endswith("install -y --no-remove -- htop")


def test_fallo_queda_registrado(client, auth, monkeypatch):
    monkeypatch.setattr(
        "app.services.action_service.run_ssh",
        lambda server, command: (100, "E: error")
    )
    url = create_server(client, auth)
    client.post(url, json=INSTALL, headers=auth("operator"))
    log = client.get(url, headers=auth("operator")).json()[0]
    assert log["status"] == "failed"


@pytest.mark.parametrize("body", [
    {"action": "install_package"},
    {"action": "install_package", "package": "sudo-"},
    {"action": "install_package", "package": "htop; reboot"},
    {"action": "install_package", "package": "-oDebug=1"},
    {"action": "update_packages", "package": "htop"},
    {"action": "reboot"},
])
def test_peticion_no_valida(client, auth, commands, body):
    url = create_server(client, auth)
    response = client.post(url, json=body, headers=auth("operator"))
    assert response.status_code == 422
    assert commands == []


def test_viewer_no_ejecuta(client, auth, commands):
    url = create_server(client, auth)
    assert client.post(url, json=INSTALL, headers=auth("viewer")).status_code == 403
    assert commands == []


def test_produccion_solo_admin(client, auth, commands):
    url = create_server(client, auth, environment="production")
    assert client.post(url, json=INSTALL, headers=auth("operator")).status_code == 403
    assert client.post(url, json=INSTALL, headers=auth("administrator")).status_code == 202


def test_sistema_no_soportado(client, auth, commands):
    url = create_server(client, auth, os_name="rhel")
    assert client.post(url, json=INSTALL, headers=auth("operator")).status_code == 400
    assert commands == []
