"""Add parent_id to collection

Revision ID: edbde1080aa9
Revises: 5a016fc24f78
Create Date: 2020-03-16 17:19:08.429120

"""
import sqlalchemy as sa
from alembic import op


# revision identifiers, used by Alembic.
revision = "edbde1080aa9"
down_revision = "5a016fc24f78"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("collection", sa.Column("parent_id", sa.Integer(), nullable=True))
    op.create_foreign_key(
        op.f("fk_collection_parent_id_collection"),
        "collection",
        "collection",
        ["parent_id"],
        ["id"],
    )


def downgrade():
    op.drop_constraint(
        op.f("fk_collection_parent_id_collection"), "collection", type_="foreignkey"
    )
    op.drop_column("collection", "parent_id")
