import os

# Configuracion de pruebas: debe definirse antes de importar la aplicacion
os.environ.update(
    APP_NAME="DCC test",
    DB_HOST="localhost",
    DB_PORT="5432",
    DB_USER="test",
    DB_PASSWORD="test",
    DB_NAME="test",
    SECRET_KEY="solo-para-tests",
    ALGORITHM="HS256",
    ACCESS_TOKEN_EXPIRE_MINUTES="5",
    SSH_KEY_PATH="/tmpo/no-existe",
    SSH_USER="test",
)

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.security import hash_password
from app.db.base import Base
from app.db.dependencies import get_db
from app.main import app
from app.models import Role, User

PASSWORD = "Prueba.123"


@pytest.fixture
def client():
    # Base de datos SQLite en memoria, nueva en cada test
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    session_factory = sessionmaker(bind=engine)

    with session_factory() as db:
        for name in ("Administrator", "Operator", "Viewer"):
            role = Role(name=name, description=name)
            db.add(User(
                username=name.lower(),
                email=f"{name.lower()}@example.com",
                password_hash=hash_password(PASSWORD),
                role=role,
            ))
        db.commit()

    def override_get_db():
        with session_factory() as db:
            yield db

    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()
    engine.dispose()


@pytest.fixture
def auth(client):
    def headers(role):
        response = client.post(
            "/auth/login",
            data={"username": f"{role}@example.com", "password": PASSWORD},
        )
        token = response.json()["access_token"]
        return {"Authorization": f"Bearer {token}"}

    return headers
