"""Add revision tables

Revision ID: 2cebc2ec5755
Revises: ad3a28636ad4
Create Date: 2019-08-17 17:16:16.053778

"""
import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = "2cebc2ec5755"
down_revision = "ad3a28636ad4"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "revision",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("timestamp", sa.DateTime(), nullable=False),
        sa.Column("transaction_type", sa.Text(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.CheckConstraint(
            "transaction_type IN ('create', 'update', 'delete')",
            name="ck_transaction_type_values",
        ),
        sa.ForeignKeyConstraint(
            ["user_id"], ["user.id"], name=op.f("fk_revision_user_id_user")
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_revision")),
    )
    op.create_table(
        "collection_revision",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("collection_id", sa.Integer(), nullable=False),
        sa.Column("revision_id", sa.Integer(), nullable=False),
        sa.Column("collection_revision_id", sa.Integer(), nullable=True),
        sa.Column("identifier", sa.Text(), nullable=True),
        sa.Column("title", sa.Text(), nullable=True),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("state", sa.Text(), nullable=True),
        sa.Column("visibility", sa.Text(), nullable=True),
        sa.ForeignKeyConstraint(
            ["collection_id"],
            ["collection.id"],
            name=op.f("fk_collection_revision_collection_id_collection"),
        ),
        sa.ForeignKeyConstraint(
            ["collection_revision_id"],
            ["collection_revision.id"],
            name=op.f(
                "fk_collection_revision_collection_revision_id_collection_revision"
            ),
        ),
        sa.ForeignKeyConstraint(
            ["revision_id"],
            ["revision.id"],
            name=op.f("fk_collection_revision_revision_id_revision"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_collection_revision")),
    )
    op.create_table(
        "group_revision",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("group_id", sa.Integer(), nullable=False),
        sa.Column("revision_id", sa.Integer(), nullable=False),
        sa.Column("group_revision_id", sa.Integer(), nullable=True),
        sa.Column("identifier", sa.Text(), nullable=True),
        sa.Column("title", sa.Text(), nullable=True),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("state", sa.Text(), nullable=True),
        sa.Column("visibility", sa.Text(), nullable=True),
        sa.ForeignKeyConstraint(
            ["group_id"], ["group.id"], name=op.f("fk_group_revision_group_id_group")
        ),
        sa.ForeignKeyConstraint(
            ["group_revision_id"],
            ["group_revision.id"],
            name=op.f("fk_group_revision_group_revision_id_group_revision"),
        ),
        sa.ForeignKeyConstraint(
            ["revision_id"],
            ["revision.id"],
            name=op.f("fk_group_revision_revision_id_revision"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_group_revision")),
    )
    op.create_table(
        "record_revision",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("record_id", sa.Integer(), nullable=False),
        sa.Column("revision_id", sa.Integer(), nullable=False),
        sa.Column("record_revision_id", sa.Integer(), nullable=True),
        sa.Column("identifier", sa.Text(), nullable=True),
        sa.Column("title", sa.Text(), nullable=True),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("extras", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("state", sa.Text(), nullable=True),
        sa.Column("visibility", sa.Text(), nullable=True),
        sa.ForeignKeyConstraint(
            ["record_id"],
            ["record.id"],
            name=op.f("fk_record_revision_record_id_record"),
        ),
        sa.ForeignKeyConstraint(
            ["record_revision_id"],
            ["record_revision.id"],
            name=op.f("fk_record_revision_record_revision_id_record_revision"),
        ),
        sa.ForeignKeyConstraint(
            ["revision_id"],
            ["revision.id"],
            name=op.f("fk_record_revision_revision_id_revision"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_record_revision")),
    )
    op.create_table(
        "file_revision",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("file_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("revision_id", sa.Integer(), nullable=False),
        sa.Column("file_revision_id", sa.Integer(), nullable=True),
        sa.Column("name", sa.Text(), nullable=True),
        sa.Column("mimetype", sa.Text(), nullable=True),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("state", sa.Text(), nullable=True),
        sa.ForeignKeyConstraint(
            ["file_id"], ["file.id"], name=op.f("fk_file_revision_file_id_file")
        ),
        sa.ForeignKeyConstraint(
            ["file_revision_id"],
            ["file_revision.id"],
            name=op.f("fk_file_revision_file_revision_id_file_revision"),
        ),
        sa.ForeignKeyConstraint(
            ["revision_id"],
            ["revision.id"],
            name=op.f("fk_file_revision_revision_id_revision"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_file_revision")),
    )


def downgrade():
    op.drop_table("file_revision")
    op.drop_table("record_revision")
    op.drop_table("group_revision")
    op.drop_table("collection_revision")
    op.drop_table("revision")
