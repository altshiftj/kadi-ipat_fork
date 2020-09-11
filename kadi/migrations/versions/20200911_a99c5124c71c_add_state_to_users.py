"""Add state to users

Revision ID: a99c5124c71c
Revises: 3b483b5bfd59
Create Date: 2020-09-11 09:31:55.519877

"""
import sqlalchemy as sa
from alembic import op

import kadi.lib.migration_types


# revision identifiers, used by Alembic.
revision = "a99c5124c71c"
down_revision = "3b483b5bfd59"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column(
        "user", sa.Column("state", sa.Text(), nullable=False, server_default="active")
    )
    op.alter_column("user", "state", server_default=None)
    op.create_check_constraint(
        "ck_state_values", "user", "state IN ('active', 'inactive')"
    )
    op.create_index(op.f("ix_user_state"), "user", ["state"], unique=False)


def downgrade():
    op.drop_index(op.f("ix_user_state"), table_name="user")
    op.drop_constraint("ck_state_values", "user", type_="check")
    op.drop_column("user", "state")
