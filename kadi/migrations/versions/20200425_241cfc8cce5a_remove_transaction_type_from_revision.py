"""Remove transaction_type from revision

Revision ID: 241cfc8cce5a
Revises: edbde1080aa9
Create Date: 2020-04-25 15:31:02.950238

"""
from alembic import op
import sqlalchemy as sa
import kadi.lib.migration_types


# revision identifiers, used by Alembic.
revision = '241cfc8cce5a'
down_revision = 'edbde1080aa9'
branch_labels = None
depends_on = None


def upgrade():
    op.drop_column('revision', 'transaction_type')


def downgrade():
    op.add_column('revision', sa.Column('transaction_type', sa.TEXT(), autoincrement=False, nullable=False, server_default=''))
    op.alter_column('revision', 'transaction_type', server_default=None)
