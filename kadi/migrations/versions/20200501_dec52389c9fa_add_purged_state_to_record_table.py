"""Add purged state to record table

Revision ID: dec52389c9fa
Revises: 241cfc8cce5a
Create Date: 2020-05-01 21:31:19.800915

"""
import sqlalchemy as sa
from alembic import op

import kadi.lib.migration_types


# revision identifiers, used by Alembic.
revision = "dec52389c9fa"
down_revision = "241cfc8cce5a"
branch_labels = None
depends_on = None


def upgrade():
    op.drop_constraint("ck_state_values", "record", type_="check")
    op.create_check_constraint(
        "ck_state_values", "record", "state IN ('active', 'deleted', 'purged')"
    )


def downgrade():
    op.execute("UPDATE record SET state='inactive' WHERE state='purged'")
    op.drop_constraint("ck_state_values", "record", type_="check")
    op.create_check_constraint(
        "ck_state_values", "record", "state IN ('active', 'deleted')"
    )
