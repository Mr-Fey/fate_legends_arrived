"""Rename character tables and fields to servants."""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "a34fd97c2e10"
down_revision: Union[str, Sequence[str], None] = "5eba7a8fa16c"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.rename_table("characters", "servants")
    op.rename_table("characterslots", "servantslots")
    op.alter_column(
        "servantslots",
        "character_id",
        new_column_name="servant_id",
        existing_type=sa.Integer(),
        existing_nullable=True,
    )

    if op.get_bind().dialect.name == "postgresql":
        op.execute("ALTER TYPE characterrarity RENAME TO servantrarity")


def downgrade() -> None:
    if op.get_bind().dialect.name == "postgresql":
        op.execute("ALTER TYPE servantrarity RENAME TO characterrarity")

    op.alter_column(
        "servantslots",
        "servant_id",
        new_column_name="character_id",
        existing_type=sa.Integer(),
        existing_nullable=True,
    )
    op.rename_table("servantslots", "characterslots")
    op.rename_table("servants", "characters")
