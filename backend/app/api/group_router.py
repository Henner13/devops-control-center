from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.auth import get_current_user
from app.core.roles import require_admin, require_operator
from app.db.dependencies import get_db
from app.schemas.group import GroupCreate, GroupResponse
from app.services.group_service import (
    create_group,
    delete_group,
    get_groups
)

router = APIRouter(
    prefix="/groups",
    tags=["Groups"]
)


@router.get(
    "",
    response_model=list[GroupResponse],
    dependencies=[Depends(get_current_user)]
)
def list_groups(db: Session = Depends(get_db)):
    return get_groups(db)


@router.post(
    "",
    response_model=GroupResponse,
    status_code=201,
    dependencies=[Depends(require_operator)]
)
def create_new_group(group: GroupCreate, db: Session = Depends(get_db)):
    return create_group(db, group)


@router.delete("/{group_id}", dependencies=[Depends(require_admin)])
def remove_group(group_id: int, db: Session = Depends(get_db)):
    return delete_group(db, group_id)