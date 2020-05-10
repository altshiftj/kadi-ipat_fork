"""Update identity models

Revision ID: 44ce36c83a73
Revises: e5ee912c7165
Create Date: 2019-12-14 16:27:09.948149

"""
import sqlalchemy as sa
from alembic import op


# revision identifiers, used by Alembic.
revision = "44ce36c83a73"
down_revision = "e5ee912c7165"
branch_labels = None
depends_on = None


def upgrade():
    op.drop_constraint("uq_ldap_identity_email", "ldap_identity", type_="unique")
    op.add_column("shib_identity", sa.Column("displayname", sa.Text(), nullable=False))
    op.drop_constraint("uq_shib_identity_email", "shib_identity", type_="unique")
    op.create_check_constraint(
        "ck_displayname_length", "ldap_identity", "char_length(displayname) <= 150"
    )
    op.create_check_constraint(
        "ck_displayname_length", "shib_identity", "char_length(displayname) <= 150"
    )


def downgrade():
    op.drop_constraint("ck_displayname_length", "shib_identity", type_="check")
    op.drop_constraint("ck_displayname_length", "ldap_identity", type_="check")
    op.create_unique_constraint("uq_shib_identity_email", "shib_identity", ["email"])
    op.drop_column("shib_identity", "displayname")
    op.create_unique_constraint("uq_ldap_identity_email", "ldap_identity", ["email"])
