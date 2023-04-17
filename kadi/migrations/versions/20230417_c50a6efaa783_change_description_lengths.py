"""Change description lengths

Revision ID: c50a6efaa783
Revises: a9babeb78f4e
Create Date: 2023-04-17 09:39:47.610713

"""
import sqlalchemy as sa
from alembic import op

import kadi.lib.migration_types


# revision identifiers, used by Alembic.
revision = "c50a6efaa783"
down_revision = "a9babeb78f4e"
branch_labels = None
depends_on = None


def _update_description_ck(length):
    description_ck = "ck_description_length"

    for tablename in ["record", "file", "upload", "collection", "template", "group"]:
        with op.batch_alter_table(tablename, schema=None) as batch_op:
            batch_op.drop_constraint(description_ck, type_="check")
            batch_op.create_check_constraint(
                description_ck, f"char_length(description) <= {length}"
            )


def upgrade():
    _update_description_ck(50_000)


def downgrade():
    _update_description_ck(10_000)
