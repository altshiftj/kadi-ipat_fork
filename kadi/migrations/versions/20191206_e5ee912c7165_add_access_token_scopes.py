"""Add access token scopes

Revision ID: e5ee912c7165
Revises: 924ed7b1ab59
Create Date: 2019-12-06 10:10:45.713181

"""
import sqlalchemy as sa
from alembic import op


# revision identifiers, used by Alembic.
revision = "e5ee912c7165"
down_revision = "924ed7b1ab59"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "access_token_scope",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("access_token_id", sa.Integer(), nullable=False),
        sa.Column("object", sa.Text(), nullable=False),
        sa.Column("action", sa.Text(), nullable=False),
        sa.ForeignKeyConstraint(
            ["access_token_id"],
            ["access_token.id"],
            name=op.f("fk_access_token_scope_access_token_id_access_token"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_access_token_scope")),
    )


def downgrade():
    op.drop_table("access_token_scope")
