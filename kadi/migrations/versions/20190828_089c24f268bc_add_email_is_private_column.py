"""Add email_is_private column

Revision ID: 089c24f268bc
Revises: 4b636ab33207
Create Date: 2019-08-28 15:22:02.846679

"""
import sqlalchemy as sa
from alembic import op


# revision identifiers, used by Alembic.
revision = "089c24f268bc"
down_revision = "4b636ab33207"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column(
        "user",
        sa.Column(
            "email_is_private", sa.Boolean(), nullable=False, server_default="True"
        ),
    )
    op.alter_column("user", "email_is_private", server_default=None)


def downgrade():
    op.drop_column("user", "email_is_private")
