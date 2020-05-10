"""Add task table and value constraints

Revision ID: 9e1ea560a18e
Revises: c83e972a6125
Create Date: 2019-06-05 20:14:18.019358

"""
import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = "9e1ea560a18e"
down_revision = "c83e972a6125"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "task",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=True),
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("state", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.CheckConstraint(
            "state IN ('pending', 'running', 'revoked', 'success', 'failure')",
            name="ck_state_values",
        ),
        sa.CheckConstraint(
            "char_length(description) >= 0 AND char_length(description) <= 100",
            name="ck_description_length",
        ),
        sa.CheckConstraint(
            "char_length(name) >= 0 AND char_length(name) <= 256", name="ck_name_length"
        ),
        sa.ForeignKeyConstraint(
            ["user_id"], ["user.id"], name=op.f("fk_task_user_id_user")
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_task")),
    )
    op.create_index(op.f("ix_task_state"), "task", ["state"], unique=False)
    op.create_index(
        "ix_user_id_name_state", "task", ["user_id", "name", "state"], unique=False
    )
    op.create_index(op.f("ix_collection_state"), "collection", ["state"], unique=False)
    op.create_index(op.f("ix_group_state"), "group", ["state"], unique=False)
    op.create_index(op.f("ix_record_state"), "record", ["state"], unique=False)
    op.create_check_constraint(
        "ck_state_values", "record", "state IN ('active', 'deleted')"
    )
    op.create_check_constraint(
        "ck_visibility_values", "record", "visibility IN ('private', 'public')"
    )
    op.create_check_constraint(
        "ck_state_values",
        "file",
        "state IN ('uploading', 'active', 'temporary', 'inactive', 'deleted')",
    )
    op.create_check_constraint(
        "ck_state_values", "collection", "state IN ('active', 'deleted')"
    )
    op.create_check_constraint(
        "ck_visibility_values", "collection", "visibility IN ('private', 'public')"
    )
    op.create_check_constraint(
        "ck_state_values", "group", "state IN ('active', 'deleted')"
    )
    op.create_check_constraint(
        "ck_visibility_values", "group", "visibility IN ('private', 'public')"
    )


def downgrade():
    op.drop_constraint("ck_state_values", "record", type_="check")
    op.drop_constraint("ck_visibility_values", "record", type_="check")
    op.drop_constraint("ck_state_values", "file", type_="check")
    op.drop_constraint("ck_state_values", "collection", type_="check")
    op.drop_constraint("ck_visibility_values", "collection", type_="check")
    op.drop_constraint("ck_state_values", "group", type_="check")
    op.drop_constraint("ck_visibility_values", "group", type_="check")
    op.drop_index(op.f("ix_record_state"), table_name="record")
    op.drop_index(op.f("ix_group_state"), table_name="group")
    op.drop_index(op.f("ix_collection_state"), table_name="collection")
    op.drop_index("ix_user_id_name_state", table_name="task")
    op.drop_index(op.f("ix_task_state"), table_name="task")
    op.drop_table("task")
