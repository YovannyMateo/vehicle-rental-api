"""add active to vehicles

Revision ID: 7d735b276136
Revises: 027f9efd658f
Create Date: 2026-09-22 11:01:32.509232

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '7d735b276136'
down_revision: Union[str, Sequence[str], None] = '027f9efd658f'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

def upgrade() -> None:
    """Upgrade schema."""

    bind = op.get_bind()
    inspector = sa.inspect(bind)

    columns = [
        column["name"]
        for column in inspector.get_columns("vehicles")
    ]

    if "active" not in columns:
        op.add_column(
            "vehicles",
            sa.Column("active", sa.Boolean(), nullable=True)
        )

    op.execute("UPDATE vehicles SET active = TRUE")

    with op.batch_alter_table("vehicles") as batch_op:
        batch_op.alter_column(
            "active",
            existing_type=sa.Boolean(),
            nullable=False
        )

def downgrade() -> None:
    """Downgrade schema."""

    with op.batch_alter_table("vehicles") as batch_op:
        batch_op.drop_column("active")