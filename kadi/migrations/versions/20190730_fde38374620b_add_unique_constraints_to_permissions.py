"""Add unique constraints to permissions

Revision ID: fde38374620b
Revises: 0f0b5833a293
Create Date: 2019-07-30 11:20:43.430575

"""
from alembic import op


# revision identifiers, used by Alembic.
revision = "fde38374620b"
down_revision = "0f0b5833a293"
branch_labels = None
depends_on = None


def upgrade():
    op.create_unique_constraint(
        "uq_permission_action_object_object_id",
        "permission",
        ["action", "object", "object_id"],
    )
    op.drop_index("ix_action_object_object_id", table_name="permission")
    op.create_unique_constraint(
        "uq_role_name_object_object_id", "role", ["name", "object", "object_id"]
    )
    op.drop_index("ix_name_object_object_id", table_name="role")


def downgrade():
    op.create_index(
        "ix_name_object_object_id",
        "role",
        ["name", "object", "object_id"],
        unique=False,
    )
    op.drop_constraint("uq_role_name_object_object_id", "role", type_="unique")
    op.create_index(
        "ix_action_object_object_id",
        "permission",
        ["action", "object", "object_id"],
        unique=False,
    )
    op.drop_constraint(
        "uq_permission_action_object_object_id", "permission", type_="unique"
    )
