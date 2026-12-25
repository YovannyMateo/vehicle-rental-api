"""make rental fields required

Revision ID: 027f9efd658f
Revises: 501c20d06a02
Create Date: 2026-09-16 10:33:26.003921

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '027f9efd658f'
down_revision: Union[str, Sequence[str], None] = '501c20d06a02'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    with op.batch_alter_table("rentals") as batch_op:
        batch_op.alter_column(
            "user_id",
            existing_type=sa.INTEGER(),
            nullable=False
        )
        batch_op.alter_column(
            "vehicle_id",
            existing_type=sa.INTEGER(),
            nullable=False
        )
        batch_op.alter_column(
            "start_date",
            existing_type=sa.DATETIME(),
            nullable=False
        )
        batch_op.alter_column(
            "end_date",
            existing_type=sa.DATETIME(),
            nullable=False
        )

def downgrade() -> None:
    with op.batch_alter_table("rentals") as batch_op:
        batch_op.alter_column(
            "end_date",
            existing_type=sa.DATETIME(),
            nullable=True
        )
        batch_op.alter_column(
            "start_date",
            existing_type=sa.DATETIME(),
            nullable=True
        )
        batch_op.alter_column(
            "vehicle_id",
            existing_type=sa.INTEGER(),
            nullable=True
        )
        batch_op.alter_column(
            "user_id",
            existing_type=sa.INTEGER(),
            nullable=True
        )