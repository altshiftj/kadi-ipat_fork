"""notification model and task result

Revision ID: f1cf2bf737c2
Revises: 9e1ea560a18e
Create Date: 2019-06-07 10:25:33.559050

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = 'f1cf2bf737c2'
down_revision = '9e1ea560a18e'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('notification',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('user_id', sa.Integer(), nullable=False),
    sa.Column('name', sa.Text(), nullable=False),
    sa.Column('data', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
    sa.Column('created_at', sa.DateTime(), nullable=False),
    sa.CheckConstraint('char_length(name) >= 0 AND char_length(name) <= 256', name='ck_name_length'),
    sa.ForeignKeyConstraint(['user_id'], ['user.id'], name=op.f('fk_notification_user_id_user')),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_notification'))
    )
    op.create_index('ix_user_id_name', 'notification', ['user_id', 'name'], unique=False)
    op.alter_column('record', 'extras',
               existing_type=postgresql.JSONB(astext_type=sa.Text()),
               nullable=True)
    op.add_column('task', sa.Column('result', postgresql.JSONB(astext_type=sa.Text()), nullable=True))


def downgrade():
    op.drop_column('task', 'result')
    op.alter_column('record', 'extras',
               existing_type=postgresql.JSONB(astext_type=sa.Text()),
               nullable=False)
    op.drop_index('ix_user_id_name', table_name='notification')
    op.drop_table('notification')
