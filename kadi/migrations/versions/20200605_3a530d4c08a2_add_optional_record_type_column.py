"""Add optional record type column

Revision ID: 3a530d4c08a2
Revises: c139d108f8b9
Create Date: 2020-06-05 14:09:59.805837

"""
import sqlalchemy as sa
from alembic import op

import kadi.lib.migration_types


# revision identifiers, used by Alembic.
revision = "3a530d4c08a2"
down_revision = "c139d108f8b9"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("record", sa.Column("type", sa.Text(), nullable=True))
    op.create_check_constraint("ck_type_length", "record", "char_length(type) <= 150")


def downgrade():
    op.drop_constraint("ck_type_length", "record", type_="check")
    op.drop_column("record", "type")
