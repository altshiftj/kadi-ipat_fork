"""Add user about and change constraints

Revision ID: bcdde97a71a5
Revises: 2cebc2ec5755
Create Date: 2019-08-18 19:36:46.303310

"""
import sqlalchemy as sa
from alembic import op


# revision identifiers, used by Alembic.
revision = "bcdde97a71a5"
down_revision = "2cebc2ec5755"
branch_labels = None
depends_on = None


def upgrade():
    op.create_unique_constraint(
        op.f("uq_ldap_identity_username"), "ldap_identity", ["username"]
    )
    op.drop_index("ix_ldap_identity_username", table_name="ldap_identity")
    op.create_unique_constraint(
        op.f("uq_shib_identity_email"), "shib_identity", ["email"]
    )
    op.create_unique_constraint(
        op.f("uq_shib_identity_username"), "shib_identity", ["username"]
    )
    op.drop_index("ix_shib_identity_email", table_name="shib_identity")
    op.drop_index("ix_shib_identity_username", table_name="shib_identity")
    op.add_column(
        "user", sa.Column("about", sa.Text(), nullable=False, server_default="")
    )
    op.alter_column("user", "about", server_default=None)
    op.create_check_constraint("ck_about_length", "user", "char_length(about) <= 10000")


def downgrade():
    op.drop_constraint("ck_about_length", "user", type_="check")
    op.drop_column("user", "about")
    op.create_index(
        "ix_shib_identity_username", "shib_identity", ["username"], unique=True
    )
    op.create_index("ix_shib_identity_email", "shib_identity", ["email"], unique=True)
    op.drop_constraint(
        op.f("uq_shib_identity_username"), "shib_identity", type_="unique"
    )
    op.drop_constraint(op.f("uq_shib_identity_email"), "shib_identity", type_="unique")
    op.create_index(
        "ix_ldap_identity_username", "ldap_identity", ["username"], unique=True
    )
    op.drop_constraint(
        op.f("uq_ldap_identity_username"), "ldap_identity", type_="unique"
    )
