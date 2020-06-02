"""Update record link table

Revision ID: c139d108f8b9
Revises: dec52389c9fa
Create Date: 2020-05-31 15:12:05.856453

"""
import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

import kadi.lib.migration_types

# revision identifiers, used by Alembic.
revision = "c139d108f8b9"
down_revision = "dec52389c9fa"
branch_labels = None
depends_on = None


def upgrade():
    op.create_check_constraint(
        "ck_name_length", "record_link", "char_length(name) <= 150"
    )
    op.add_column(
        "record_link",
        sa.Column(
            "last_modified", kadi.lib.migration_types.UTCDateTime(), nullable=False
        ),
    )
    op.drop_column("record_link", "data")


def downgrade():
    op.add_column(
        "record_link",
        sa.Column(
            "data",
            postgresql.JSONB(astext_type=sa.Text()),
            autoincrement=False,
            nullable=True,
        ),
    )
    op.drop_column("record_link", "last_modified")
    op.drop_constraint("ck_name_length", "record_link", type_="check")
