"""Add access token table

Revision ID: 0f5710acc977
Revises: ba4cc33f65da
Create Date: 2019-06-19 14:18:54.363612

"""
import sqlalchemy as sa
from alembic import op


# revision identifiers, used by Alembic.
revision = "0f5710acc977"
down_revision = "ba4cc33f65da"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "access_token",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column("token_hash", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("expires_at", sa.DateTime(), nullable=True),
        sa.CheckConstraint(
            "char_length(name) >= 0 AND char_length(name) <= 150", name="ck_name_length"
        ),
        sa.ForeignKeyConstraint(
            ["user_id"], ["user.id"], name=op.f("fk_access_token_user_id_user")
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_access_token")),
    )
    op.create_index(
        op.f("ix_access_token_token_hash"), "access_token", ["token_hash"], unique=False
    )


def downgrade():
    op.drop_index(op.f("ix_access_token_token_hash"), table_name="access_token")
    op.drop_table("access_token")
