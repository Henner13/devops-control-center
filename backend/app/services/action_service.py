from datetime import datetime

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.action_logs import ActionEnum, ActionLog, ActionStatusEnum
from app.models.server import Server
from app.models.user import User
from app.schemas.action import ActionCreate
from app.services.server_service import get_server_by_id
from app.services.ssh_service import run_ssh
from app.services.validators import validate_package_name

APT_SYSTEMS = {"ubuntu", "debian"}
MAX_OUTPUT = 20_000
ACTIVE = (ActionStatusEnum.pending.value, ActionStatusEnum.running.value)

APT = "sudo -n env DEBIAN_FRONTEND=noninteractive apt-get -o DPkg::Lock::Timeout=60"


def build_command(action: str, package: str | None) -> str:
    # Solo comandos fijos; el unico dato variable es el paquete, ya validado
    if action == ActionEnum.update_packages.value:
        return f"{APT} update && {APT} upgrade -y"
    if action == ActionEnum.install_package.value:
        name = validate_package_name(package)
        return f"{APT} update && {APT} install -y --no-remove -- {name}"
    raise ValueError("Accion no soportada")


def create_action(
    db: Session,
    server_id: int,
    data: ActionCreate,
    user: User,
) -> ActionLog:
    server = get_server_by_id(db, server_id)

    if server.environment == "production" and user.role.name != "Administrator":
        raise HTTPException(
            status_code=403,
            detail="Only administrators can run actions in production"
        )

    if server.os_name.strip().lower() not in APT_SYSTEMS:
        raise HTTPException(
            status_code=400,
            detail="Only Ubuntu and Debian are supported for now"
        )

    busy = db.query(ActionLog).filter(
        ActionLog.server_id == server_id,
        ActionLog.status.in_(ACTIVE)
    ).first()

    if busy:
        raise HTTPException(
            status_code=409,
            detail="Server already has an action in progress"
        )

    log = ActionLog(
        server_id=server_id,
        user_id=user.id,
        action=data.action.value,
        parameters=data.package,
        status=ActionStatusEnum.pending.value,
    )
    db.add(log)
    db.commit()
    db.refresh(log)
    return log


def execute_action(bind, action_id: int) -> None:
    """Se ejecuta en segundo plano, con su propia sesion."""
    with Session(bind) as db:
        log = db.get(ActionLog, action_id)
        if log is None:
            return
        server = db.get(Server, log.server_id)
        log.status = ActionStatusEnum.running.value
        db.commit()

        try:
            command = build_command(log.action, log.parameters)
            code, output = run_ssh(server, command)
        except Exception as error:
            code, output = 1, f"Error interno: {error}"

        log.status = (
            ActionStatusEnum.success.value if code == 0
            else ActionStatusEnum.failed.value
        )
        log.output = output[-MAX_OUTPUT:]
        log.finished_at = datetime.utcnow()
        db.commit()


def fail_interrupted_actions(db: Session) -> None:
    """Al arrancar, cierra las acciones que un reinicio dejo a medias."""
    db.query(ActionLog).filter(ActionLog.status.in_(ACTIVE)).update(
        {
            "status": ActionStatusEnum.failed.value,
            "output": "Interrumpida por un reinicio de la API",
            "finished_at": datetime.utcnow(),
        },
        synchronize_session=False,
    )
    db.commit()


def get_actions(db: Session, server_id: int) -> list[ActionLog]:
    get_server_by_id(db, server_id)
    return (
        db.query(ActionLog)
        .filter(ActionLog.server_id == server_id)
        .order_by(ActionLog.id.desc())
        .limit(50)
        .all()
    )
