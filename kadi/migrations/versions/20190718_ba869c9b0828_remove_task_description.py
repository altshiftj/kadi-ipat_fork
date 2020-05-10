"""Remove task description

Revision ID: ba869c9b0828
Revises: 3b5cf6dae14b
Create Date: 2019-07-18 11:13:23.651943

"""
import sqlalchemy as sa
from alembic import op


# revision identifiers, used by Alembic.
revision = "ba869c9b0828"
down_revision = "3b5cf6dae14b"
branch_labels = None
depends_on = None


def upgrade():
    op.drop_column("task", "description")


def downgrade():
    op.add_column(
        "task",
        sa.Column(
            "description",
            sa.TEXT(),
            autoincrement=False,
            nullable=False,
            server_default="",
        ),
    )
    op.alter_column("task", "description", server_default=None)
