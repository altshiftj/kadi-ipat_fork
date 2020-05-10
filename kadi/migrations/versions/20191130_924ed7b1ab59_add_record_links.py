"""Add record links

Revision ID: 924ed7b1ab59
Revises: 749693e953b5
Create Date: 2019-11-30 23:47:18.567393

"""
import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = "924ed7b1ab59"
down_revision = "749693e953b5"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "record_link",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("record_from_id", sa.Integer(), nullable=False),
        sa.Column("record_to_id", sa.Integer(), nullable=False),
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column("data", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(
            ["record_from_id"],
            ["record.id"],
            name=op.f("fk_record_link_record_from_id_record"),
        ),
        sa.ForeignKeyConstraint(
            ["record_to_id"],
            ["record.id"],
            name=op.f("fk_record_link_record_to_id_record"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_record_link")),
    )


def downgrade():
    op.drop_table("record_link")
