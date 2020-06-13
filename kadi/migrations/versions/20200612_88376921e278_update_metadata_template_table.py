"""Update metadata_template table

Revision ID: 88376921e278
Revises: 572981cb95d9
Create Date: 2020-06-12 21:10:33.958888

"""
import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

import kadi.lib.migration_types

# revision identifiers, used by Alembic.
revision = "88376921e278"
down_revision = "572981cb95d9"
branch_labels = None
depends_on = None


def upgrade():
    conn = op.get_bind()

    op.rename_table("metadata_template", "template")
    op.add_column(
        "template",
        sa.Column("type", sa.Text(), nullable=False, server_default="extras"),
    )
    op.alter_column("template", "type", server_default=None)
    op.create_index(op.f("ix_template_type"), "template", ["type"], unique=False)
    op.create_check_constraint(
        "ck_type_values", "template", "type IN ('record', 'extras')"
    )

    # Template actions and roles at the time this migration was created.
    actions = ["read", "update", "permissions", "delete"]
    roles = [
        ("member", ["read"]),
        ("editor", ["read", "update"]),
        ("admin", ["read", "update", "permissions", "delete"]),
    ]

    # Setup the default permissions and roles for all existing templates.
    templates = conn.execute(
        """
        SELECT id, user_id
        FROM template
        """
    )

    for template in templates:
        permission_ids = {}
        for action in actions:
            permission_id = (
                conn.execute(
                    """
                    INSERT INTO permission (action, object, object_id)
                    VALUES ('{action}', 'template', {template_id})
                    RETURNING id
                    """.format(
                        action=action, template_id=template.id
                    )
                )
                .fetchone()
                .id
            )

            permission_ids[action] = permission_id

        for name, actions in roles:
            role_id = (
                conn.execute(
                    """
                    INSERT INTO role (name, object, object_id)
                    VALUES ('{name}', 'template', {template_id})
                    RETURNING id
                    """.format(
                        name=name, template_id=template.id
                    )
                )
                .fetchone()
                .id
            )

            for action in actions:
                op.execute(
                    """
                    INSERT INTO role_permission (role_id, permission_id)
                    VALUES ({role_id}, {permission_id})
                    """.format(
                        role_id=role_id, permission_id=permission_ids[action]
                    )
                )

            # Add the admin role to the template's creator.
            if name == "admin":
                op.execute(
                    """
                    INSERT INTO user_role (user_id, role_id)
                    VALUES ({user_id}, {role_id})
                    """.format(
                        user_id=template.user_id, role_id=role_id
                    )
                )

    # System roles at the time this migration was created.
    system_roles = {
        "admin": ["create", "read", "update", "permissions", "delete"],
        "member": ["create"],
        "guest": [""],
    }

    # Add the missing global permissions for templates to the existing system roles.
    for role_name, actions in system_roles.items():
        role = conn.execute(
            """
            SELECT id
            FROM role
            WHERE (name='{name}' AND object IS NULL AND object_id IS NULL)
            """.format(
                name=role_name
            )
        ).fetchone()

        if role is not None:
            for action in actions:
                permission = conn.execute(
                    """
                    SELECT id
                    FROM permission
                    WHERE (action='{action}' AND object='template'
                           AND object_id IS NULL)
                    """.format(
                        action=action
                    )
                ).fetchone()

                if permission is None:
                    permission_id = (
                        conn.execute(
                            """
                            INSERT INTO permission (action, object, object_id)
                            VALUES ('{action}', 'template', NULL)
                            RETURNING id
                            """.format(
                                action=action
                            )
                        )
                        .fetchone()
                        .id
                    )
                else:
                    permission_id = permission.id

                op.execute(
                    """
                    INSERT INTO role_permission (role_id, permission_id)
                    VALUES ({role_id}, {permission_id})
                    """.format(
                        role_id=role.id, permission_id=permission_id
                    )
                )


def downgrade():
    # Remove all global template permissions.
    op.execute(
        """
        DELETE FROM role_permission
        WHERE permission_id IN (
            SELECT id
            FROM permission
            WHERE object='template' AND object_id IS NULL
        )
        """
    )
    op.execute(
        """
        DELETE FROM permission
        WHERE object='template' AND object_id IS NULL
        """
    )

    # Remove all template permissions and roles of users and groups, even if
    # fine-grained permissions are not used at the time this migration was created.
    op.execute(
        """
        DELETE FROM user_role
        WHERE role_id IN (
            SELECT id
            FROM role
            WHERE object='template'
        )
        """
    )
    op.execute(
        """
        DELETE FROM user_permission
        WHERE permission_id IN (
            SELECT id
            FROM role
            WHERE object='template'
        )
        """
    )
    op.execute(
        """
        DELETE FROM group_role
        WHERE role_id IN (
            SELECT id
            FROM role
            WHERE object='template'
        )
        """
    )
    op.execute(
        """
        DELETE FROM group_permission
        WHERE permission_id IN (
            SELECT id
            FROM role
            WHERE object='template'
        )
        """
    )

    # Remove all template roles and permissions.
    op.execute(
        """
        DELETE FROM role_permission
        WHERE role_id IN (
            SELECT id
            FROM role
            WHERE object='template'
        )
        """
    )
    op.execute(
        """
        DELETE FROM role
        WHERE object='template'
        """
    )
    op.execute(
        """
        DELETE FROM permission
        WHERE object='template'
        """
    )

    op.drop_constraint("ck_type_values", "template", type_="check")
    op.drop_index(op.f("ix_template_type"), table_name="template")
    op.drop_column("template", "type")
    op.rename_table("template", "metadata_template")
