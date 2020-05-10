"""Clean up indices and constraints

Revision ID: 1d9649d24ff9
Revises: 44ce36c83a73
Create Date: 2019-12-26 16:55:15.767698

"""
import sqlalchemy as sa
from alembic import op


# revision identifiers, used by Alembic.
revision = "1d9649d24ff9"
down_revision = "44ce36c83a73"
branch_labels = None
depends_on = None


def upgrade():
    op.create_index(
        op.f("ix_ldap_identity_username"), "ldap_identity", ["username"], unique=True
    )
    op.drop_constraint("uq_ldap_identity_username", "ldap_identity", type_="unique")
    op.create_index(
        op.f("ix_shib_identity_username"), "shib_identity", ["username"], unique=True
    )
    op.drop_constraint("uq_shib_identity_username", "shib_identity", type_="unique")
    op.drop_constraint("ck_name_length", "task", type_="check")

    op.alter_column("file", "magic_mimetype", existing_type=sa.TEXT(), nullable=True)


def downgrade():
    op.execute(
        """
        UPDATE file
        SET magic_mimetype='application/octet-stream'
        WHERE magic_mimetype IS NULL
        """
    )
    op.alter_column("file", "magic_mimetype", existing_type=sa.TEXT(), nullable=False)

    op.create_check_constraint(
        "ck_name_length", "task", "char_length(name) >= 0 AND char_length(name) <= 256"
    )
    op.create_unique_constraint(
        "uq_shib_identity_username", "shib_identity", ["username"]
    )
    op.drop_index(op.f("ix_shib_identity_username"), table_name="shib_identity")
    op.create_unique_constraint(
        "uq_ldap_identity_username", "ldap_identity", ["username"]
    )
    op.drop_index(op.f("ix_ldap_identity_username"), table_name="ldap_identity")
