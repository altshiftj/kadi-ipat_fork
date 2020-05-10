"""Remove global user permission

Revision ID: 243cbe0a8b22
Revises: 1d9649d24ff9
Create Date: 2020-01-15 15:15:53.528414

"""
import sqlalchemy as sa
from alembic import op


# revision identifiers, used by Alembic.
revision = "243cbe0a8b22"
down_revision = "1d9649d24ff9"
branch_labels = None
depends_on = None


def upgrade():
    op.execute(
        """
        DELETE FROM role_permission
        WHERE permission_id IN (
            SELECT id
            FROM permission
            WHERE action='read' AND object='user' AND object_id IS NULL
        )
        """
    )

    op.execute(
        """
        DELETE FROM permission
        WHERE action='read' AND object='user' AND object_id IS NULL
        """
    )


def _insert_role_permission(role_name):
    op.execute(
        """
        INSERT INTO role_permission (role_id, permission_id)
        SELECT role.id as role_id,
               permission.id as permission_id
        FROM role, permission
        WHERE role.name='{role_name}' AND role.object IS NULL AND role.object_id IS NULL
          AND permission.action='read' AND permission.object='user' AND permission.object_id IS NULL
        """.format(
            role_name=role_name
        )
    )


def downgrade():
    op.execute(
        """
        INSERT INTO permission (action, object, object_id)
        VALUES ('read', 'user', NULL)
        """
    )

    _insert_role_permission("member")
    _insert_role_permission("admin")
