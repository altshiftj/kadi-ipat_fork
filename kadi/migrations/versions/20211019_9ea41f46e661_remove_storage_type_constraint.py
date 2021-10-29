"""remove_storage_type_constraint

Revision ID: 9ea41f46e661
Revises: 251515abdbd9
Create Date: 2021-10-19 13:07:13.668009

"""
from alembic import op


# revision identifiers, used by Alembic.
revision = "9ea41f46e661"
down_revision = "251515abdbd9"
branch_labels = None
depends_on = None


def upgrade():
    op.execute("ALTER TABLE file DROP CONSTRAINT IF EXISTS ck_storage_type_values")


def downgrade():
    """Check constraint is not re-added.

    Re-adding the storage type constraint could lead to conflicts in the data
    when storage types are not contained in the constraint.
    """
