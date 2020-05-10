"""Add user image and local display name

Revision ID: 20acfbd81b85
Revises: ff29ffb498a3
Create Date: 2019-07-04 15:06:19.679364

"""
import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = "20acfbd81b85"
down_revision = "ff29ffb498a3"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("local_identity", sa.Column("displayname", sa.Text(), nullable=False))
    op.add_column(
        "user", sa.Column("image_name", postgresql.UUID(as_uuid=True), nullable=True)
    )
    op.create_check_constraint(
        "ck_displayname_length", "local_identity", "char_length(displayname) <= 150"
    )


def downgrade():
    op.drop_constraint("ck_displayname_length", "local_identity", type_="check")
    op.drop_column("user", "image_name")
    op.drop_column("local_identity", "displayname")
