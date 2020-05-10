"""Remove obsolete user_group table

Revision ID: 2750f5bb73db
Revises: fde38374620b
Create Date: 2019-08-07 19:53:34.339164

"""
import sqlalchemy as sa
from alembic import op


# revision identifiers, used by Alembic.
revision = "2750f5bb73db"
down_revision = "fde38374620b"
branch_labels = None
depends_on = None


def upgrade():
    op.drop_table("user_group")


def downgrade():
    op.create_table(
        "user_group",
        sa.Column("user_id", sa.INTEGER(), autoincrement=False, nullable=False),
        sa.Column("group_id", sa.INTEGER(), autoincrement=False, nullable=False),
        sa.ForeignKeyConstraint(
            ["group_id"], ["group.id"], name="fk_user_group_group_id_group"
        ),
        sa.ForeignKeyConstraint(
            ["user_id"], ["user.id"], name="fk_user_group_user_id_user"
        ),
        sa.PrimaryKeyConstraint("user_id", "group_id", name="pk_user_group"),
    )
