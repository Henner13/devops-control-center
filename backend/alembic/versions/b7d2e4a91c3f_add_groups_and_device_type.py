"""add groups and device type

Revision ID: b7d2e4a91c3f
Revises: 8098ee4520ae
Create Date: 2026-12-12 12:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = 'b7d2e4a91c3f'
down_revision: Union[str, Sequence[str], None] = '8098ee4520ae'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        'groups',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('description', sa.String(length=255), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('name')
    )
    op.add_column(
        'servers',
        sa.Column(
            'device_type',
            sa.String(length=20),
            server_default='server',
            nullable=False
        )
    )
    op.add_column('servers', sa.Column('group_id', sa.Integer(), nullable=True))
    op.create_foreign_key(
        'fk_servers_group_id',
        'servers', 'groups',
        ['group_id'], ['id'],
        ondelete='SET NULL'
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_constraint('fk_servers_group_id', 'servers', type_='foreignkey')
    op.drop_column('servers', 'group_id')
    op.drop_column('servers', 'device_type')
    op.drop_table('groups')