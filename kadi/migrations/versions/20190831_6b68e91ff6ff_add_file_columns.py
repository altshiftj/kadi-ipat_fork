"""Add file columns

Revision ID: 6b68e91ff6ff
Revises: 089c24f268bc
Create Date: 2019-08-31 17:28:58.467236

"""
import sqlalchemy as sa
from alembic import op


# revision identifiers, used by Alembic.
revision = "6b68e91ff6ff"
down_revision = "089c24f268bc"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column(
        "file",
        sa.Column(
            "magic_mimetype",
            sa.Text(),
            nullable=False,
            server_default="application/octet-stream",
        ),
    )
    op.alter_column("file", "magic_mimetype", server_default=None)
    op.add_column(
        "file",
        sa.Column("storage_type", sa.Text(), nullable=False, server_default="local"),
    )
    op.alter_column("file", "storage_type", server_default=None)
    op.create_check_constraint(
        "ck_storage_type_values", "file", "storage_type IN ('local')"
    )


def downgrade():
    op.drop_constraint("ck_storage_type_values", "file", type_="check")
    op.drop_column("file", "storage_type")
    op.drop_column("file", "magic_mimetype")
