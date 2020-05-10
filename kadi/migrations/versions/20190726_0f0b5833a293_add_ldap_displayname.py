"""Add LDAP displayname

Revision ID: 0f0b5833a293
Revises: f387bd2fb3f2
Create Date: 2019-07-26 16:55:37.956394

"""
import sqlalchemy as sa
from alembic import op


# revision identifiers, used by Alembic.
revision = "0f0b5833a293"
down_revision = "f387bd2fb3f2"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("ldap_identity", sa.Column("displayname", sa.Text(), nullable=False))
    op.create_unique_constraint(
        op.f("uq_ldap_identity_email"), "ldap_identity", ["email"]
    )
    op.drop_index("ix_ldap_identity_email", table_name="ldap_identity")


def downgrade():
    op.create_index("ix_ldap_identity_email", "ldap_identity", ["email"], unique=True)
    op.drop_constraint(op.f("uq_ldap_identity_email"), "ldap_identity", type_="unique")
    op.drop_column("ldap_identity", "displayname")
