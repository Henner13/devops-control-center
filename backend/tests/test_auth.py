import pytest


def test_login_con_contrasena_incorrecta(client):
    response = client.post(
        "/auth/login",
        data={"username": "viewer@example.com", "password": "mala"},
    )
    assert response.status_code == 401


@pytest.mark.parametrize("path", ["/users", "/users/1", "/roles", "/servers"])
def test_sin_token_no_hay_acceso(client, path):
    assert client.get(path).status_code == 401


@pytest.mark.parametrize("role", ["operator", "viewer"])
def test_solo_admin_gestiona_usuarios_y_roles(client, auth, role):
    assert client.get("/users", headers=auth(role)).status_code == 403
    assert client.get("/roles", headers=auth(role)).status_code == 403


def test_cualquier_usuario_ve_su_perfil(client, auth):
    response = client.get("/users/me", headers=auth("viewer"))
    assert response.json()["role_name"] == "Viewer"
