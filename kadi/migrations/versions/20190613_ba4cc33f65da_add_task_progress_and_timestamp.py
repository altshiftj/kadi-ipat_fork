"""Add task progress and timestamp

Revision ID: ba4cc33f65da
Revises: f1cf2bf737c2
Create Date: 2019-06-13 09:03:50.533206

"""
import sqlalchemy as sa
from alembic import op


# revision identifiers, used by Alembic.
revision = "ba4cc33f65da"
down_revision = "f1cf2bf737c2"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("task", sa.Column("last_modified", sa.DateTime(), nullable=False))
    op.add_column("task", sa.Column("progress", sa.Integer(), nullable=False))
    op.create_check_constraint(
        "ck_progress_range", "task", "progress >= 0 AND progress <= 100"
    )


def downgrade():
    op.drop_constraint("ck_progress_range", "task", type_="check")
    op.drop_column("task", "progress")
    op.drop_column("task", "last_modified")
