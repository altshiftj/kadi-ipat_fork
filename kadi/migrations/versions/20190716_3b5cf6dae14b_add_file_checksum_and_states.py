"""Add file checksum and states

Revision ID: 3b5cf6dae14b
Revises: 05f6cf4f0ebc
Create Date: 2019-07-16 08:47:33.830574

"""
import sqlalchemy as sa
from alembic import op


# revision identifiers, used by Alembic.
revision = "3b5cf6dae14b"
down_revision = "05f6cf4f0ebc"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("file", sa.Column("checksum", sa.Text(), nullable=True))
    op.drop_constraint("ck_state_values", "file", type_="check")
    op.create_check_constraint(
        "ck_state_values",
        "file",
        "state IN ('uploading', 'processing', 'active', 'temporary', 'inactive', 'deleted')",
    )
    op.create_check_constraint(
        "ck_checksum_length", "file", "char_length(checksum) <= 256"
    )


def downgrade():
    op.execute("UPDATE file SET state='inactive' WHERE state='processing'")
    op.drop_constraint("ck_checksum_length", "file", type_="check")
    op.drop_constraint("ck_state_values", "file", type_="check")
    op.create_check_constraint(
        "ck_state_values",
        "file",
        "state IN ('uploading', 'active', 'temporary', 'inactive', 'deleted')",
    )
    op.drop_column("file", "checksum")
