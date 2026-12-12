from fastapi import APIRouter, BackgroundTasks, Depends
from sqlalchemy.orm import Session

from app.core.roles import require_operator
from app.db.dependencies import get_db
from app.models.user import User
from app.schemas.action import ActionCreate, ActionResponse
from app.services.action_service import (
    create_action,
    execute_action,
    get_actions
)

router = APIRouter(
    prefix="/servers/{server_id}/actions",
    tags=["Actions"]
)


@router.post("", response_model=ActionResponse, status_code=202)
def run_action(
    server_id: int,
    data: ActionCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_operator)
):
    log = create_action(db, server_id, data, current_user)
    background_tasks.add_task(execute_action, db.get_bind(), log.id)
    return log


@router.get("", response_model=list[ActionResponse])
def list_actions(
    server_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_operator)
):
    return get_actions(db, server_id)