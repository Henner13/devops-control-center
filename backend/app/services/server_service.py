from fastapi import HTTPException

from sqlalchemy.orm import Session

from app.models.server import Server

from app.schemas.server import (
    ServerCreate,
    ServerUpdate
)
from app.services.monitor_service import check_server
from app.services.group_service import get_group_by_id
from concurrent.futures import ThreadPoolExecutor

def create_server(
    db: Session,
    server_data: ServerCreate,
    user_id: int
):
    existing_ip = db.query(Server).filter(
        Server.ip_address == str(server_data.ip_address),
        Server.ssh_port == server_data.ssh_port
    ).first()

    if existing_ip:
        raise HTTPException(
            status_code=409,
            detail="IP address and port already in use"
        )

    existing_hostname = db.query(Server).filter(
        Server.hostname == server_data.hostname
    ).first()

    if existing_hostname:
        raise HTTPException(
            status_code=409,
            detail="Hostname already exists"
        )

    if server_data.group_id is not None:
        get_group_by_id(db, server_data.group_id)

    server = Server(
        name=server_data.name,
        hostname=server_data.hostname,
        ip_address=str(server_data.ip_address),
        ssh_port=server_data.ssh_port,
        os_name=server_data.os_name,
        os_version=server_data.os_version,
        environment=server_data.environment.value,
        device_type=server_data.device_type.value,
        group_id=server_data.group_id,
        status="unknown",
        description=server_data.description,
        created_by=user_id
    )

    db.add(server)

    db.commit()

    db.refresh(server)

    return server


def get_servers(
    db: Session,
    device_type: str | None = None,
    group_id: int | None = None
):
    query = db.query(Server)
    if device_type is not None:
        query = query.filter(Server.device_type == device_type)
    if group_id is not None:
        query = query.filter(Server.group_id == group_id)
    return query.order_by(Server.name).all()


def get_server_by_id(
    db: Session,
    server_id: int
):
    server = db.query(Server).filter(
        Server.id == server_id
    ).first()

    if not server:
        raise HTTPException(
            status_code=404,
            detail="Server not found"
        )

    return server


def update_server(
    db: Session,
    server_id: int,
    server_data: ServerUpdate
):
    server = get_server_by_id(
        db,
        server_id
    )

    update_data = server_data.model_dump(
        exclude_unset=True
    )

    if "ip_address" in update_data:
        update_data["ip_address"] = str(update_data["ip_address"])

    new_ip = update_data.get("ip_address", server.ip_address)
    new_port = update_data.get("ssh_port", server.ssh_port)

    existing = db.query(Server).filter(
        Server.ip_address == new_ip,
        Server.ssh_port == new_port,
        Server.id != server_id
    ).first()

    if existing:
        raise HTTPException(
            status_code=409,
            detail="IP address and port already in use"
        )

    if "hostname" in update_data:

        existing_hostname = db.query(Server).filter(
            Server.hostname == update_data["hostname"],
            Server.id != server_id
        ).first()

        if existing_hostname:
            raise HTTPException(
                status_code=409,
                detail="Hostname already exists"
            )

    if update_data.get("group_id") is not None:
        get_group_by_id(db, update_data["group_id"])

    if "device_type" in update_data:
        update_data["device_type"] = (
            update_data["device_type"].value
        )

    if "environment" in update_data:
        update_data["environment"] = (
            update_data["environment"].value
        )

    if "status" in update_data:
        update_data["status"] = (
            update_data["status"].value
        )

    for field, value in update_data.items():
        setattr(
            server,
            field,
            value
        )

    db.commit()

    db.refresh(server)

    return server


def refresh_server_status(db,server_id):
    server = get_server_by_id(
        db, 
        server_id
    )
    server.status = check_server(server)
    db.commit()
    db.refresh(server)
    return server

MAX_WORKERS = 10


def refresh_all_servers_status(db):
    servers = get_servers(db)

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as pool:
        estados = list(pool.map(check_server, servers))

    for server, estado in zip(servers, estados):
        server.status = estado

    db.commit()

    return servers


def delete_server(
    db: Session,
    server_id: int
):
    server = get_server_by_id(
        db,
        server_id
    )

    db.delete(server)

    db.commit()

    return {
        "message": "Server deleted successfully"
    }
