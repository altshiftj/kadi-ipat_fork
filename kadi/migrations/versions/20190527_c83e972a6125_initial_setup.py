"""Initial setup

Revision ID: c83e972a6125
Revises:
Create Date: 2019-05-27 22:13:48.352114

"""
import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = "c83e972a6125"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "permission",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("action", sa.Text(), nullable=False),
        sa.Column("object", sa.Text(), nullable=False),
        sa.Column("object_id", sa.Integer(), nullable=True),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_permission")),
    )
    op.create_index(
        "ix_action_object", "permission", ["action", "object"], unique=False
    )
    op.create_index(
        "ix_action_object_object_id",
        "permission",
        ["action", "object", "object_id"],
        unique=False,
    )
    op.create_table(
        "role",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column("object", sa.Text(), nullable=True),
        sa.Column("object_id", sa.Integer(), nullable=True),
        sa.CheckConstraint(
            "(object IS NULL AND object_id IS NULL) OR (object IS NOT NULL AND object_id IS NOT NULL)",
            name="ck_system_role",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_role")),
    )
    op.create_index(
        "ix_name_object_object_id",
        "role",
        ["name", "object", "object_id"],
        unique=False,
    )
    op.create_index(
        "ix_object_object_id", "role", ["object", "object_id"], unique=False
    )
    op.create_table(
        "user",
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("last_modified", sa.DateTime(), nullable=False),
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("new_user_id", sa.Integer(), nullable=True),
        sa.Column("latest_identity_id", sa.Integer(), nullable=True),
        sa.ForeignKeyConstraint(
            ["latest_identity_id"],
            ["identity.id"],
            name=op.f("fk_user_latest_identity_id_identity"),
            use_alter=True,
        ),
        sa.ForeignKeyConstraint(
            ["new_user_id"], ["user.id"], name=op.f("fk_user_new_user_id_user")
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_user")),
    )
    op.create_table(
        "collection",
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("last_modified", sa.DateTime(), nullable=False),
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("identifier", sa.Text(), nullable=False),
        sa.Column("title", sa.Text(), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("state", sa.Text(), nullable=False),
        sa.Column("visibility", sa.Text(), nullable=False),
        sa.CheckConstraint(
            "char_length(description) >= 0 AND char_length(description) <= 10000",
            name="ck_description_length",
        ),
        sa.CheckConstraint(
            "char_length(identifier) >= 0 AND char_length(identifier) <= 50",
            name="ck_identifier_length",
        ),
        sa.CheckConstraint(
            "char_length(title) >= 0 AND char_length(title) <= 150",
            name="ck_title_length",
        ),
        sa.ForeignKeyConstraint(
            ["user_id"], ["user.id"], name=op.f("fk_collection_user_id_user")
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_collection")),
    )
    op.create_index(
        op.f("ix_collection_identifier"), "collection", ["identifier"], unique=True
    )
    op.create_index(
        op.f("ix_collection_visibility"), "collection", ["visibility"], unique=False
    )
    op.create_table(
        "group",
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("last_modified", sa.DateTime(), nullable=False),
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("identifier", sa.Text(), nullable=False),
        sa.Column("title", sa.Text(), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("state", sa.Text(), nullable=False),
        sa.Column("visibility", sa.Text(), nullable=False),
        sa.Column("image_name", postgresql.UUID(as_uuid=True), nullable=True),
        sa.CheckConstraint(
            "char_length(description) >= 0 AND char_length(description) <= 10000",
            name="ck_description_length",
        ),
        sa.CheckConstraint(
            "char_length(identifier) >= 0 AND char_length(identifier) <= 50",
            name="ck_identifier_length",
        ),
        sa.CheckConstraint(
            "char_length(title) >= 0 AND char_length(title) <= 150",
            name="ck_title_length",
        ),
        sa.ForeignKeyConstraint(
            ["user_id"], ["user.id"], name=op.f("fk_group_user_id_user")
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_group")),
    )
    op.create_index(op.f("ix_group_identifier"), "group", ["identifier"], unique=True)
    op.create_index(op.f("ix_group_visibility"), "group", ["visibility"], unique=False)
    op.create_table(
        "identity",
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("last_modified", sa.DateTime(), nullable=False),
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("type", sa.Text(), nullable=False),
        sa.ForeignKeyConstraint(
            ["user_id"], ["user.id"], name=op.f("fk_identity_user_id_user")
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_identity")),
    )
    op.create_table(
        "record",
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("last_modified", sa.DateTime(), nullable=False),
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("identifier", sa.Text(), nullable=False),
        sa.Column("title", sa.Text(), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("extras", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("state", sa.Text(), nullable=False),
        sa.Column("visibility", sa.Text(), nullable=False),
        sa.CheckConstraint(
            "char_length(description) >= 0 AND char_length(description) <= 10000",
            name="ck_description_length",
        ),
        sa.CheckConstraint(
            "char_length(identifier) >= 0 AND char_length(identifier) <= 50",
            name="ck_identifier_length",
        ),
        sa.CheckConstraint(
            "char_length(title) >= 0 AND char_length(title) <= 150",
            name="ck_title_length",
        ),
        sa.ForeignKeyConstraint(
            ["user_id"], ["user.id"], name=op.f("fk_record_user_id_user")
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_record")),
    )
    op.create_index(op.f("ix_record_identifier"), "record", ["identifier"], unique=True)
    op.create_index(
        op.f("ix_record_visibility"), "record", ["visibility"], unique=False
    )
    op.create_table(
        "role_permission",
        sa.Column("role_id", sa.Integer(), nullable=False),
        sa.Column("permission_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["permission_id"],
            ["permission.id"],
            name=op.f("fk_role_permission_permission_id_permission"),
        ),
        sa.ForeignKeyConstraint(
            ["role_id"], ["role.id"], name=op.f("fk_role_permission_role_id_role")
        ),
        sa.PrimaryKeyConstraint(
            "role_id", "permission_id", name=op.f("pk_role_permission")
        ),
    )
    op.create_table(
        "user_permission",
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("permission_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["permission_id"],
            ["permission.id"],
            name=op.f("fk_user_permission_permission_id_permission"),
        ),
        sa.ForeignKeyConstraint(
            ["user_id"], ["user.id"], name=op.f("fk_user_permission_user_id_user")
        ),
        sa.PrimaryKeyConstraint(
            "user_id", "permission_id", name=op.f("pk_user_permission")
        ),
    )
    op.create_table(
        "user_role",
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("role_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["role_id"], ["role.id"], name=op.f("fk_user_role_role_id_role")
        ),
        sa.ForeignKeyConstraint(
            ["user_id"], ["user.id"], name=op.f("fk_user_role_user_id_user")
        ),
        sa.PrimaryKeyConstraint("user_id", "role_id", name=op.f("pk_user_role")),
    )
    op.create_table(
        "file",
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("last_modified", sa.DateTime(), nullable=False),
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("record_id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column("state", sa.Text(), nullable=False),
        sa.Column("size", sa.BigInteger(), nullable=False),
        sa.Column("mimetype", sa.Text(), nullable=False),
        sa.Column("chunk_count", sa.Integer(), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.CheckConstraint(
            "char_length(description) >= 0 AND char_length(description) <= 10000",
            name="ck_description_length",
        ),
        sa.CheckConstraint(
            "char_length(mimetype) >= 0 AND char_length(mimetype) <= 256",
            name="ck_mimetype_length",
        ),
        sa.CheckConstraint(
            "char_length(name) >= 0 AND char_length(name) <= 256", name="ck_name_length"
        ),
        sa.ForeignKeyConstraint(
            ["record_id"], ["record.id"], name=op.f("fk_file_record_id_record")
        ),
        sa.ForeignKeyConstraint(
            ["user_id"], ["user.id"], name=op.f("fk_file_user_id_user")
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_file")),
    )
    op.create_index(op.f("ix_file_state"), "file", ["state"], unique=False)
    op.create_table(
        "group_collection",
        sa.Column("group_id", sa.Integer(), nullable=False),
        sa.Column("collection_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["collection_id"],
            ["collection.id"],
            name=op.f("fk_group_collection_collection_id_collection"),
        ),
        sa.ForeignKeyConstraint(
            ["group_id"], ["group.id"], name=op.f("fk_group_collection_group_id_group")
        ),
        sa.PrimaryKeyConstraint(
            "group_id", "collection_id", name=op.f("pk_group_collection")
        ),
    )
    op.create_table(
        "group_permission",
        sa.Column("group_id", sa.Integer(), nullable=False),
        sa.Column("permission_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["group_id"], ["group.id"], name=op.f("fk_group_permission_group_id_group")
        ),
        sa.ForeignKeyConstraint(
            ["permission_id"],
            ["permission.id"],
            name=op.f("fk_group_permission_permission_id_permission"),
        ),
        sa.PrimaryKeyConstraint(
            "group_id", "permission_id", name=op.f("pk_group_permission")
        ),
    )
    op.create_table(
        "group_record",
        sa.Column("group_id", sa.Integer(), nullable=False),
        sa.Column("record_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["group_id"], ["group.id"], name=op.f("fk_group_record_group_id_group")
        ),
        sa.ForeignKeyConstraint(
            ["record_id"], ["record.id"], name=op.f("fk_group_record_record_id_record")
        ),
        sa.PrimaryKeyConstraint("group_id", "record_id", name=op.f("pk_group_record")),
    )
    op.create_table(
        "group_role",
        sa.Column("group_id", sa.Integer(), nullable=False),
        sa.Column("role_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["group_id"], ["group.id"], name=op.f("fk_group_role_group_id_group")
        ),
        sa.ForeignKeyConstraint(
            ["role_id"], ["role.id"], name=op.f("fk_group_role_role_id_role")
        ),
        sa.PrimaryKeyConstraint("group_id", "role_id", name=op.f("pk_group_role")),
    )
    op.create_table(
        "ldap_identity",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("username", sa.Text(), nullable=False),
        sa.Column("email", sa.Text(), nullable=False),
        sa.ForeignKeyConstraint(
            ["id"], ["identity.id"], name=op.f("fk_ldap_identity_id_identity")
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_ldap_identity")),
    )
    op.create_index(
        op.f("ix_ldap_identity_email"), "ldap_identity", ["email"], unique=True
    )
    op.create_index(
        op.f("ix_ldap_identity_username"), "ldap_identity", ["username"], unique=True
    )
    op.create_table(
        "local_identity",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("username", sa.Text(), nullable=False),
        sa.Column("email", sa.Text(), nullable=False),
        sa.Column("password_hash", sa.Text(), nullable=True),
        sa.Column("email_confirmed", sa.Boolean(), nullable=False),
        sa.CheckConstraint(
            "char_length(email) >= 0 AND char_length(email) <= 256",
            name="ck_email_length",
        ),
        sa.CheckConstraint(
            "char_length(username) >= 3 AND char_length(username) <= 50",
            name="ck_username_length",
        ),
        sa.ForeignKeyConstraint(
            ["id"], ["identity.id"], name=op.f("fk_local_identity_id_identity")
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_local_identity")),
    )
    op.create_index(
        op.f("ix_local_identity_username"), "local_identity", ["username"], unique=True
    )
    op.create_table(
        "record_collection",
        sa.Column("record_id", sa.Integer(), nullable=False),
        sa.Column("collection_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["collection_id"],
            ["collection.id"],
            name=op.f("fk_record_collection_collection_id_collection"),
        ),
        sa.ForeignKeyConstraint(
            ["record_id"],
            ["record.id"],
            name=op.f("fk_record_collection_record_id_record"),
        ),
        sa.PrimaryKeyConstraint(
            "record_id", "collection_id", name=op.f("pk_record_collection")
        ),
    )
    op.create_table(
        "shib_identity",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("username", sa.Text(), nullable=False),
        sa.Column("email", sa.Text(), nullable=False),
        sa.ForeignKeyConstraint(
            ["id"], ["identity.id"], name=op.f("fk_shib_identity_id_identity")
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_shib_identity")),
    )
    op.create_index(
        op.f("ix_shib_identity_email"), "shib_identity", ["email"], unique=True
    )
    op.create_index(
        op.f("ix_shib_identity_username"), "shib_identity", ["username"], unique=True
    )
    op.create_table(
        "user_group",
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("group_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["group_id"], ["group.id"], name=op.f("fk_user_group_group_id_group")
        ),
        sa.ForeignKeyConstraint(
            ["user_id"], ["user.id"], name=op.f("fk_user_group_user_id_user")
        ),
        sa.PrimaryKeyConstraint("user_id", "group_id", name=op.f("pk_user_group")),
    )
    op.create_table(
        "chunk",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("file_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("index", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["file_id"], ["file.id"], name=op.f("fk_chunk_file_id_file")
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_chunk")),
        sa.UniqueConstraint("file_id", "index", name="uq_chunk_file_id_index"),
    )

    op.create_foreign_key(
        "user_latest_identity_id_fkey",
        "user",
        "identity",
        ["latest_identity_id"],
        ["id"],
    )


def downgrade():
    op.drop_constraint("user_latest_identity_id_fkey", "user", type_="foreignkey")

    op.drop_table("chunk")
    op.drop_table("user_group")
    op.drop_index(op.f("ix_shib_identity_username"), table_name="shib_identity")
    op.drop_index(op.f("ix_shib_identity_email"), table_name="shib_identity")
    op.drop_table("shib_identity")
    op.drop_table("record_collection")
    op.drop_index(op.f("ix_local_identity_username"), table_name="local_identity")
    op.drop_table("local_identity")
    op.drop_index(op.f("ix_ldap_identity_username"), table_name="ldap_identity")
    op.drop_index(op.f("ix_ldap_identity_email"), table_name="ldap_identity")
    op.drop_table("ldap_identity")
    op.drop_table("group_role")
    op.drop_table("group_record")
    op.drop_table("group_permission")
    op.drop_table("group_collection")
    op.drop_index(op.f("ix_file_state"), table_name="file")
    op.drop_table("file")
    op.drop_table("user_role")
    op.drop_table("user_permission")
    op.drop_table("role_permission")
    op.drop_index(op.f("ix_record_visibility"), table_name="record")
    op.drop_index(op.f("ix_record_identifier"), table_name="record")
    op.drop_table("record")
    op.drop_table("identity")
    op.drop_index(op.f("ix_group_visibility"), table_name="group")
    op.drop_index(op.f("ix_group_identifier"), table_name="group")
    op.drop_table("group")
    op.drop_index(op.f("ix_collection_visibility"), table_name="collection")
    op.drop_index(op.f("ix_collection_identifier"), table_name="collection")
    op.drop_table("collection")
    op.drop_table("user")
    op.drop_index("ix_object_object_id", table_name="role")
    op.drop_index("ix_name_object_object_id", table_name="role")
    op.drop_table("role")
    op.drop_index("ix_action_object_object_id", table_name="permission")
    op.drop_index("ix_action_object", table_name="permission")
    op.drop_table("permission")
