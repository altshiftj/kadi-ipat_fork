"""Make descriptions non nullable

Revision ID: ff29ffb498a3
Revises: 0f5710acc977
Create Date: 2019-06-25 11:05:38.443815

"""
import sqlalchemy as sa
from alembic import op


# revision identifiers, used by Alembic.
revision = "ff29ffb498a3"
down_revision = "0f5710acc977"
branch_labels = None
depends_on = None


def upgrade():
    op.alter_column(
        "collection",
        "description",
        existing_type=sa.TEXT(),
        nullable=False,
        server_default="",
    )
    op.alter_column("collection", "description", server_default=None)
    op.alter_column(
        "group",
        "description",
        existing_type=sa.TEXT(),
        nullable=False,
        server_default="",
    )
    op.alter_column("group", "description", server_default=None)
    op.alter_column(
        "record",
        "description",
        existing_type=sa.TEXT(),
        nullable=False,
        server_default="",
    )
    op.alter_column("record", "description", server_default=None)
    op.alter_column(
        "file",
        "description",
        existing_type=sa.TEXT(),
        nullable=False,
        server_default="",
    )
    op.alter_column("file", "description", server_default=None)
    op.alter_column(
        "task",
        "description",
        existing_type=sa.TEXT(),
        nullable=False,
        server_default="",
    )
    op.alter_column("task", "description", server_default=None)


def downgrade():
    op.alter_column("task", "description", existing_type=sa.TEXT(), nullable=True)
    op.alter_column("file", "description", existing_type=sa.TEXT(), nullable=True)
    op.alter_column("record", "description", existing_type=sa.TEXT(), nullable=True)
    op.alter_column("group", "description", existing_type=sa.TEXT(), nullable=True)
    op.alter_column("collection", "description", existing_type=sa.TEXT(), nullable=True)
