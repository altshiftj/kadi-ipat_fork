"""Add metadata template table

Revision ID: f387bd2fb3f2
Revises: 4537ebd06e0e
Create Date: 2019-07-20 23:06:50.000622

"""
import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = "f387bd2fb3f2"
down_revision = "4537ebd06e0e"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "metadata_template",
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("last_modified", sa.DateTime(), nullable=False),
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column("data", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.CheckConstraint("char_length(name) <= 150", name="ck_name_length"),
        sa.ForeignKeyConstraint(
            ["user_id"], ["user.id"], name=op.f("fk_metadata_template_user_id_user")
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_metadata_template")),
    )


def downgrade():
    op.drop_table("metadata_template")
