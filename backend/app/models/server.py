from datetime import datetime

from sqlalchemy import ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Server(Base):
    __tablename__ = "servers"

    __table_args__ = (
        UniqueConstraint(
            "ip_address",
            "ssh_port",
            name="uq_servers_ip_port"
        ),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True
    )

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    hostname: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    ip_address: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    ssh_port: Mapped[int] = mapped_column(
        nullable=False,
        default=22,
        server_default="22"
    )

    os_name: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    os_version: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    environment: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    device_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="server",
        server_default="server"
    )

    group_id: Mapped[int | None] = mapped_column(
        ForeignKey(
            "groups.id",
            name="fk_servers_group_id",
            ondelete="SET NULL"
        ),
        nullable=True
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="unknown"
    )

    description: Mapped[str] = mapped_column(
        String(255),
        nullable=True
    )

    created_by: Mapped[int] = mapped_column(
        ForeignKey("users.id")
    )

    created_at: Mapped[datetime] = mapped_column(
        default=datetime.utcnow
    )

    updated_at: Mapped[datetime] = mapped_column(
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )

    creator = relationship(
        "User",
        back_populates="servers"
    )
