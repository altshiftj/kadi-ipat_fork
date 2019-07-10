"""non nullable fields

Revision ID: ff29ffb498a3
Revises: 0f5710acc977
Create Date: 2019-06-25 11:05:38.443815

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = 'ff29ffb498a3'
down_revision = '0f5710acc977'
branch_labels = None
depends_on = None


def upgrade():
    op.alter_column('collection', 'description',
               existing_type=sa.TEXT(),
               nullable=False)
    op.alter_column('group', 'description',
               existing_type=sa.TEXT(),
               nullable=False)
    op.alter_column('record', 'description',
               existing_type=sa.TEXT(),
               nullable=False)
    op.alter_column('record', 'extras',
               existing_type=postgresql.JSONB(astext_type=sa.Text()),
               nullable=False)
    op.alter_column('file', 'description',
               existing_type=sa.TEXT(),
               nullable=False)
    op.alter_column('task', 'description',
               existing_type=sa.TEXT(),
               nullable=False)


def downgrade():
    op.alter_column('task', 'description',
               existing_type=sa.TEXT(),
               nullable=True)
    op.alter_column('file', 'description',
               existing_type=sa.TEXT(),
               nullable=True)
    op.alter_column('record', 'extras',
               existing_type=postgresql.JSONB(astext_type=sa.Text()),
               nullable=True)
    op.alter_column('record', 'description',
               existing_type=sa.TEXT(),
               nullable=True)
    op.alter_column('group', 'description',
               existing_type=sa.TEXT(),
               nullable=True)
    op.alter_column('collection', 'description',
               existing_type=sa.TEXT(),
               nullable=True)
