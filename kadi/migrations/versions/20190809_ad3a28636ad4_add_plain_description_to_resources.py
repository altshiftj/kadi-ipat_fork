"""Add plain description to resources

Revision ID: ad3a28636ad4
Revises: 2750f5bb73db
Create Date: 2019-08-09 11:14:44.600014

"""
import sqlalchemy as sa
from alembic import op


# revision identifiers, used by Alembic.
revision = "ad3a28636ad4"
down_revision = "2750f5bb73db"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column(
        "collection",
        sa.Column("plain_description", sa.Text(), nullable=False, server_default=""),
    )
    op.alter_column("collection", "plain_description", server_default=None)
    op.add_column(
        "group",
        sa.Column("plain_description", sa.Text(), nullable=False, server_default=""),
    )
    op.alter_column("group", "plain_description", server_default=None)
    op.add_column(
        "record",
        sa.Column("plain_description", sa.Text(), nullable=False, server_default=""),
    )
    op.alter_column("record", "plain_description", server_default=None)


def downgrade():
    op.drop_column("record", "plain_description")
    op.drop_column("group", "plain_description")
    op.drop_column("collection", "plain_description")
