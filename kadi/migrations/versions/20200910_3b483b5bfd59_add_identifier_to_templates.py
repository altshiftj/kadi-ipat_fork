"""Add identifier to templates

Revision ID: 3b483b5bfd59
Revises: 6c25b3e92108
Create Date: 2020-09-10 17:07:06.739210

"""
import sqlalchemy as sa
from alembic import op

import kadi.lib.migration_types


# revision identifiers, used by Alembic.
revision = "3b483b5bfd59"
down_revision = "6c25b3e92108"
branch_labels = None
depends_on = None


def upgrade():
    conn = op.get_bind()
    op.execute(
        """
        DELETE FROM template
        """
    )

    op.add_column("template", sa.Column("identifier", sa.Text(), nullable=False))
    op.add_column("template", sa.Column("title", sa.Text(), nullable=False))
    op.create_index(
        op.f("ix_template_identifier"), "template", ["identifier"], unique=True
    )
    op.drop_column("template", "name")
    op.create_index(
        op.f("ix_temporary_file_state"), "temporary_file", ["state"], unique=False
    )


def downgrade():
    conn = op.get_bind()
    op.execute(
        """
        DELETE FROM template
        """
    )

    op.drop_index(op.f("ix_temporary_file_state"), table_name="temporary_file")
    op.add_column(
        "template", sa.Column("name", sa.TEXT(), autoincrement=False, nullable=False)
    )
    op.drop_index(op.f("ix_template_identifier"), table_name="template")
    op.drop_column("template", "title")
    op.drop_column("template", "identifier")
