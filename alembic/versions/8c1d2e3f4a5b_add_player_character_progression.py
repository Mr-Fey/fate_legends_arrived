"""Add player character progression models.

Revision ID: 8c1d2e3f4a5b
Revises: a34fd97c2e10
Create Date: 2026-11-28 13:21:40

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "8c1d2e3f4a5b"
down_revision: Union[str, Sequence[str], None] = "a34fd97c2e10"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "characters",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("index", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=32), nullable=False),
        sa.Column(
            "race",
            sa.Enum(
                "Нежить",
                "Маг",
                "Гражданский",
                "Апостол",
                "Слуга",
                name="characterrace",
            ),
            nullable=False,
        ),
        sa.Column(
            "rank",
            sa.Enum("E", "D", "C", "B", "A", "EX", name="standardrank"),
            nullable=False,
        ),
        sa.Column("experience", sa.Integer(), server_default="0", nullable=False),
        sa.Column("next_rank_experience", sa.Integer(), server_default="100", nullable=False),
        sa.Column(
            "character_class",
            sa.Enum("Mage", "Apostle", "Undead", "Civilian", "Servant", name="characterclass"),
            nullable=True,
        ),
        sa.Column("school", sa.String(length=32), nullable=True),
        sa.Column("clan", sa.String(length=32), nullable=True),
        sa.Column("characteristics", sa.JSON(), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("full_description", sa.Text(), nullable=True),
        sa.Column("banners", sa.JSON(), nullable=False),
        sa.Column("icon", sa.Text(), nullable=True),
        sa.Column("user_id", sa.BigInteger(), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id", "index", name="uq_user_character_index"),
    )
    op.create_table(
        "characterabilities",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("character_id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=64), nullable=False),
        sa.Column(
            "rank",
            sa.Enum("E", "D", "C", "B", "A", "EX", name="standardrank"),
            nullable=False,
        ),
        sa.Column("experience", sa.Integer(), server_default="0", nullable=False),
        sa.Column("next_rank_experience", sa.Integer(), server_default="100", nullable=False),
        sa.Column("is_favorite", sa.Boolean(), server_default=sa.text("0"), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.ForeignKeyConstraint(["character_id"], ["characters.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("character_id", "name", name="uq_character_ability_name"),
    )
def downgrade() -> None:
    op.drop_table("characterabilities")
    op.drop_table("characters")
