"""Add chunk columns and constraints

Revision ID: 05f6cf4f0ebc
Revises: 20acfbd81b85
Create Date: 2019-07-14 14:30:06.864209

"""
import sqlalchemy as sa
from alembic import op


# revision identifiers, used by Alembic.
revision = "05f6cf4f0ebc"
down_revision = "20acfbd81b85"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("chunk", sa.Column("size", sa.Integer(), nullable=False))
    op.add_column("chunk", sa.Column("state", sa.Text(), nullable=False))
    op.create_index(op.f("ix_chunk_state"), "chunk", ["state"], unique=False)
    op.create_check_constraint(
        "ck_state_values", "chunk", "state IN ('inactive', 'active')"
    )


def downgrade():
    op.drop_constraint("ck_state_values", "chunk", type_="check")
    op.drop_index(op.f("ix_chunk_state"), table_name="chunk")
    op.drop_column("chunk", "state")
    op.drop_column("chunk", "size")
