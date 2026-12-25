"""make vehicle available not nullable

Revision ID: 6baa23e794c7
Revises: 7d735b276136
Create Date: 2026-12-23 12:15:37.105057

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '6baa23e794c7'
down_revision: Union[str, Sequence[str], None] = '7d735b276136'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:

    with op.batch_alter_table("vehicles") as batch_op:
        batch_op.alter_column(
            "available",
            existing_type=sa.Boolean(),
            nullable=False
        )


def downgrade() -> None:

    with op.batch_alter_table("vehicles") as batch_op:
        batch_op.alter_column(
            "available",
            existing_type=sa.Boolean(),
            nullable=True
        )