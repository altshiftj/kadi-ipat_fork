"""Split files into multiple tables

Revision ID: 6c25b3e92108
Revises: 88376921e278
Create Date: 2020-07-04 13:05:48.131878

"""
import pathlib

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

import kadi.lib.migration_types

# revision identifiers, used by Alembic.
revision = "6c25b3e92108"
down_revision = "88376921e278"
branch_labels = None
depends_on = None


def _generate_unique_filename(filename, conn):
    index = 1
    path = pathlib.Path(filename)

    while True:
        filename = f"{path.stem}_{index}{path.suffix}"

        counter = 1
        while len(filename) > 256:
            filename = f"{path.stem[:len(path.stem - counter)]}_{index}{path.suffix}"
            counter += 1

        file = conn.execute(
            """
            SELECT id
            FROM file
            WHERE state='active' AND name='{}'
            """.format(
                filename
            )
        ).fetchone()

        if file is None:
            break

        index += 1

    return filename


def upgrade():
    conn = op.get_bind()

    # Migrating all ongoing uploads and chunks would in theory be possible, but it is
    # probably not worth it at this point in the lifecycle of the application. Note that
    # this can potentially lead to inconsistencies between the file storage and the
    # database, which should be resolved separately.
    op.execute(
        """
        DELETE FROM chunk
        """
    )

    op.execute(
        """
        DELETE FROM file
        WHERE state='uploading' OR state='processing' OR state='temporary'
        """
    )

    # Migrate all duplicate names of existing active files.
    files = conn.execute(
        """
        SELECT id, name
        FROM file
        WHERE state='active'
        ORDER BY name, created_at
        """
    )

    prev_filename = None
    counter = 1

    for file in files:
        if file.name == prev_filename:
            filename = _generate_unique_filename(file.name, conn)

            op.execute(
                """
                UPDATE file
                SET name='{filename}'
                WHERE id='{id}'
                """.format(
                    filename=filename, id=file.id
                )
            )

        prev_filename = file.name

    # Add temporary file table.
    op.create_table(
        "temporary_file",
        sa.Column("created_at", kadi.lib.migration_types.UTCDateTime(), nullable=False),
        sa.Column(
            "last_modified", kadi.lib.migration_types.UTCDateTime(), nullable=False
        ),
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("record_id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column("size", sa.BigInteger(), nullable=False),
        sa.Column("mimetype", sa.Text(), nullable=False),
        sa.Column("state", sa.Text(), nullable=False),
        sa.CheckConstraint("state IN ('active', 'inactive')", name="ck_state_values"),
        sa.CheckConstraint("char_length(mimetype) <= 256", name="ck_mimetype_length"),
        sa.CheckConstraint("char_length(name) <= 256", name="ck_name_length"),
        sa.CheckConstraint("size >= 0", name="ck_size_range"),
        sa.ForeignKeyConstraint(
            ["record_id"],
            ["record.id"],
            name=op.f("fk_temporary_file_record_id_record"),
        ),
        sa.ForeignKeyConstraint(
            ["user_id"], ["user.id"], name=op.f("fk_temporary_file_user_id_user")
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_temporary_file")),
    )

    # Add upload table.
    op.create_table(
        "upload",
        sa.Column("created_at", kadi.lib.migration_types.UTCDateTime(), nullable=False),
        sa.Column(
            "last_modified", kadi.lib.migration_types.UTCDateTime(), nullable=False
        ),
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("record_id", sa.Integer(), nullable=False),
        sa.Column("file_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column("size", sa.BigInteger(), nullable=False),
        sa.Column("mimetype", sa.Text(), nullable=False),
        sa.Column("checksum", sa.Text(), nullable=True),
        sa.Column("chunk_count", sa.Integer(), nullable=False),
        sa.Column("state", sa.Text(), nullable=False),
        sa.CheckConstraint(
            "state IN ('active', 'inactive', 'processing')", name="ck_state_values"
        ),
        sa.CheckConstraint("char_length(checksum) <= 256", name="ck_checksum_length"),
        sa.CheckConstraint("char_length(mimetype) <= 256", name="ck_mimetype_length"),
        sa.CheckConstraint("char_length(name) <= 256", name="ck_name_length"),
        sa.CheckConstraint("chunk_count >= 1", name="ck_chunk_count_range"),
        sa.CheckConstraint("size >= 0", name="ck_size_range"),
        sa.ForeignKeyConstraint(
            ["file_id"], ["file.id"], name=op.f("fk_upload_file_id_file")
        ),
        sa.ForeignKeyConstraint(
            ["record_id"], ["record.id"], name=op.f("fk_upload_record_id_record")
        ),
        sa.ForeignKeyConstraint(
            ["user_id"], ["user.id"], name=op.f("fk_upload_user_id_user")
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_upload")),
    )
    op.create_index(op.f("ix_upload_state"), "upload", ["state"], unique=False)

    # Modify chunk table.
    op.add_column(
        "chunk", sa.Column("upload_id", postgresql.UUID(as_uuid=True), nullable=False)
    )
    op.create_unique_constraint(
        "uq_chunk_upload_id_index", "chunk", ["upload_id", "index"]
    )
    op.drop_constraint("uq_chunk_file_id_index", "chunk", type_="unique")
    op.drop_constraint("fk_chunk_file_id_file", "chunk", type_="foreignkey")
    op.create_foreign_key(
        op.f("fk_chunk_upload_id_upload"), "chunk", "upload", ["upload_id"], ["id"]
    )
    op.drop_column("chunk", "file_id")

    # Modify file table.
    op.create_index(
        "uq_file_record_id_name",
        "file",
        ["record_id", "name"],
        unique=True,
        postgresql_where=sa.text("state = 'active'"),
    )
    op.drop_column("file", "description")
    op.drop_column("file", "chunk_count")
    op.drop_constraint("ck_state_values", "file", type_="check")
    op.create_check_constraint(
        "ck_state_values", "file", "state IN ('active', 'inactive', 'deleted')",
    )

    # Modify file revision table.
    op.add_column("file_revision", sa.Column("checksum", sa.Text(), nullable=True))
    op.add_column("file_revision", sa.Column("size", sa.BigInteger(), nullable=True))
    op.drop_column("file_revision", "description")


def downgrade():
    # Delete all existing chunks.
    op.execute(
        """
        DELETE FROM chunk
        """
    )

    # Modify file revision table.
    op.add_column(
        "file_revision",
        sa.Column("description", sa.TEXT(), autoincrement=False, nullable=True),
    )
    op.drop_column("file_revision", "size")
    op.drop_column("file_revision", "checksum")

    # Modify file table.
    op.add_column(
        "file",
        sa.Column(
            "chunk_count",
            sa.INTEGER(),
            autoincrement=False,
            nullable=False,
            server_default="0",
        ),
    )
    op.alter_column("file", "chunk_count", server_default=None)
    op.create_check_constraint("ck_chunk_count_range", "file", "chunk_count >= 0")
    op.add_column(
        "file",
        sa.Column(
            "description",
            sa.TEXT(),
            autoincrement=False,
            nullable=False,
            server_default="",
        ),
    )
    op.alter_column("file", "description", server_default=None)
    op.create_check_constraint(
        "ck_description_length",
        "file",
        "char_length(description) >= 0 AND char_length(description) <= 10000",
    )
    op.drop_index("uq_file_record_id_name", table_name="file")
    op.drop_constraint("ck_state_values", "file", type_="check")
    op.create_check_constraint(
        "ck_state_values",
        "file",
        "state IN ('active', 'inactive', 'temporary', 'deleted', 'uploading',"
        " 'processing')",
    )

    # Modify chunk table.
    op.add_column(
        "chunk",
        sa.Column("file_id", postgresql.UUID(), autoincrement=False, nullable=False),
    )
    op.drop_constraint(op.f("fk_chunk_upload_id_upload"), "chunk", type_="foreignkey")
    op.create_foreign_key("fk_chunk_file_id_file", "chunk", "file", ["file_id"], ["id"])
    op.create_unique_constraint("uq_chunk_file_id_index", "chunk", ["file_id", "index"])
    op.drop_constraint("uq_chunk_upload_id_index", "chunk", type_="unique")
    op.drop_column("chunk", "upload_id")

    # Remove upload table.
    op.drop_index(op.f("ix_upload_state"), table_name="upload")
    op.drop_table("upload")

    # Remove temporary file table.
    op.drop_table("temporary_file")
