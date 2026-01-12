"""Add collection_record_rule table

Revision ID: c34b2a1d6e7f
Revises: cb4e5d34000c
Create Date: 2025-02-12 12:00:00.000000
"""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

import kadi.lib.migration_types


# revision identifiers, used by Alembic.
revision = "c34b2a1d6e7f"
down_revision = "cb4e5d34000c"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "collection_record_rule",
        sa.Column("created_at", kadi.lib.migration_types.UTCDateTime(), nullable=False),
        sa.Column(
            "last_modified", kadi.lib.migration_types.UTCDateTime(), nullable=False
        ),
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("collection_id", sa.Integer(), nullable=False),
        sa.Column("owner_id", sa.Integer(), nullable=False),
        sa.Column("role_name", sa.Text(), nullable=False),
        sa.Column("type", sa.Text(), nullable=False),
        sa.Column("condition", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.ForeignKeyConstraint(
            ["collection_id"],
            ["collection.id"],
            name=op.f("fk_collection_record_rule_collection_id_collection"),
        ),
        sa.ForeignKeyConstraint(
            ["owner_id"],
            ["user.id"],
            name=op.f("fk_collection_record_rule_owner_id_user"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_collection_record_rule")),
    )
    op.create_index(
        "ix_collection_record_rule_collection_id_owner_id",
        "collection_record_rule",
        ["collection_id", "owner_id"],
        unique=False,
    )


def downgrade():
    op.drop_index(
        "ix_collection_record_rule_collection_id_owner_id",
        table_name="collection_record_rule",
    )
    op.drop_table("collection_record_rule")
