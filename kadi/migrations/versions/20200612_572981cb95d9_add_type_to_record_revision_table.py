"""Add type to record revision table

Revision ID: 572981cb95d9
Revises: 3a530d4c08a2
Create Date: 2020-06-12 21:00:47.788277

"""
import sqlalchemy as sa
from alembic import op

import kadi.lib.migration_types


# revision identifiers, used by Alembic.
revision = "572981cb95d9"
down_revision = "3a530d4c08a2"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("record_revision", sa.Column("type", sa.Text(), nullable=True))


def downgrade():
    op.drop_column("record_revision", "type")
