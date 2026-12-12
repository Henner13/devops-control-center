# DevOps Control Center

API para gestionar servidores Linux, hecha con FastAPI y PostgreSQL.

## Estado

- Autenticacion JWT y roles: `Administrator`, `Operator`, `Viewer`
- Gestion de usuarios, roles y servidores
- Comprobacion periodica de que cada servidor responde
- Instalar y actualizar paquetes en Ubuntu y Debian por SSH
- Pendiente: RHEL, Windows, vulnerabilidades y panel web

## Requisitos

Docker (en Windows: Docker Desktop con integracion WSL), Python 3.12 o superior y Git.

## Instalacion

```bash
docker compose up -d
cd backend
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
sed -i "s/^SECRET_KEY=.*/SECRET_KEY=$(openssl rand -hex 32)/" .env
alembic upgrade head
python seed.py
uvicorn app.main:app --reload
```

Documentacion interactiva: http://localhost:8000/docs (en el login, `username` es el email).

## Acciones remotas

`POST /servers/{id}/actions` lanza la accion en segundo plano:

```json
{"action": "update_packages"}
{"action": "install_package", "package": "htop"}
```

`GET /servers/{id}/actions` muestra el estado y la salida. En produccion solo puede ejecutarlas un `Administrator`. El usuario SSH necesita `sudo` sin contraseña. Ejecuta la API con un solo proceso.


## Tests

No necesitan PostgreSQL.

```bash
cd backend
pip install -r requirements-dev.txt
pytest
```

## Permisos

| Accion                     | Viewer | Operator | Administrator |
|----------------------------|:------:|:--------:|:-------------:|
| Ver servidores             |   si   |    si    |      si       |
| Crear y editar servidores  |   no   |    si    |      si       |
| Borrar servidores          |   no   |    no    |      si       |
| Gestionar usuarios y roles |   no   |    no    |      si       |
