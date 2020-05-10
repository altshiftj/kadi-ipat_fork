"""Add workflow table

Revision ID: 5a016fc24f78
Revises: 243cbe0a8b22
Create Date: 2020-02-08 18:45:19.945248

"""
import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = "5a016fc24f78"
down_revision = "243cbe0a8b22"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "workflow",
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("last_modified", sa.DateTime(), nullable=False),
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column("data", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.CheckConstraint("char_length(name) <= 150", name="ck_name_length"),
        sa.ForeignKeyConstraint(
            ["user_id"], ["user.id"], name=op.f("fk_workflow_user_id_user")
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_workflow")),
    )


def downgrade():
    op.drop_table("workflow")
