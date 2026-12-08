from datetime import datetime
from enum import Enum

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class ActionEnum(str, Enum):
    update_packages="update_packages"
    install_package="install_package"

class ActionStatusEnum(str, Enum):
    pending = "pending"
    running = "running"
    success = "success"
    failed = "failed"

class ActionLog(Base):
    __tablename__ = "action_logs"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True
    )

    server_id: Mapped[int] = mapped_column(
        ForeignKey("servers.id", ondelete="CASCADE"),
        nullable=False
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False
    )

    action: Mapped[str] = mapped_column(
        String(30),
        nullable=False
    )

    parameters: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="pending"
    )

    output: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        default=datetime.utcnow
    )

    finished_at: Mapped[datetime | None] = mapped_column(
        nullable=True
    )