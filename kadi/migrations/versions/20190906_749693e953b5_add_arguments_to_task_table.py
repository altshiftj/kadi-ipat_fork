"""Add arguments to task table

Revision ID: 749693e953b5
Revises: 6b68e91ff6ff
Create Date: 2019-09-06 22:19:45.351073

"""
import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = "749693e953b5"
down_revision = "6b68e91ff6ff"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column(
        "task",
        sa.Column(
            "arguments",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=False,
            server_default="{}",
        ),
    )
    op.alter_column("task", "arguments", server_default=None)


def downgrade():
    op.drop_column("task", "arguments")
