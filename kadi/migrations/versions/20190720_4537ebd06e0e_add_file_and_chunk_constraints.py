"""Add file and chunk constraints

Revision ID: 4537ebd06e0e
Revises: ba869c9b0828
Create Date: 2019-07-20 15:12:41.408147

"""
from alembic import op


# revision identifiers, used by Alembic.
revision = '4537ebd06e0e'
down_revision = 'ba869c9b0828'
branch_labels = None
depends_on = None


def upgrade():
    op.create_check_constraint('ck_size_range', 'file', 'size >= 0')
    op.create_check_constraint('ck_chunk_count_range', 'file', 'chunk_count >= 0')
    op.create_check_constraint('ck_index_range', 'chunk', 'index >= 0')
    op.create_check_constraint('ck_size_range', 'chunk', 'size >= 0')


def downgrade():
    op.drop_constraint('ck_size_range', 'chunk', type_='check')
    op.drop_constraint('ck_index_range', 'chunk', type_='check')
    op.drop_constraint('ck_chunk_count_range', 'file', type_='check')
    op.drop_constraint('ck_size_range', 'file', type_='check')
