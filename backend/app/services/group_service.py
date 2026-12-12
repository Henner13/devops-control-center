from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.group import Group
from app.models.server import Server
from app.schemas.group import GroupCreate


def get_group_by_id(db: Session, group_id: int) -> Group:
    group = db.get(Group, group_id)
    if not group:
        raise HTTPException(status_code=404, detail="Group not found")
    return group


def get_groups(db: Session) -> list[Group]:
    return db.query(Group).order_by(Group.name).all()


def create_group(db: Session, data: GroupCreate) -> Group:
    if db.query(Group).filter(Group.name == data.name).first():
        raise HTTPException(status_code=409, detail="Group already exists")

    group = Group(name=data.name, description=data.description)
    db.add(group)
    db.commit()
    db.refresh(group)
    return group


def delete_group(db: Session, group_id: int):
    group = get_group_by_id(db, group_id)
    # Los equipos no se borran: se quedan sin grupo
    db.query(Server).filter(Server.group_id == group_id).update(
        {"group_id": None},
        synchronize_session=False
    )
    db.delete(group)
    db.commit()
    return {"message": "Group deleted successfully"}