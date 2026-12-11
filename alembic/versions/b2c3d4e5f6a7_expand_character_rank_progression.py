"""Expand character ranks for the new progression scale.

Revision ID: b2c3d4e5f6a7
Revises: 8c1d2e3f4a5b
Create Date: 2026-11-28 16:40:00
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "b2c3d4e5f6a7"
down_revision: Union[str, Sequence[str], None] = "8c1d2e3f4a5b"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


RANKS = (
    "F",
    "E",
    "D",
    "C",
    "B-",
    "B",
    "B+",
    "A-",
    "A",
    "A+",
    "A++",
    "S-",
    "S",
    "S+",
    "EX",
)

RANK_EXPERIENCE = {
    "F": 60,
    "E": 100,
    "D": 160,
    "C": 200,
    "B-": 200,
    "B": 220,
    "B+": 300,
    "A-": 320,
    "A": 350,
    "A+": 370,
    "A++": 404,
    "S-": 444,
    "S": 480,
    "S+": 0,
    "EX": 0,
}

OLD_RANKS = ("E", "D", "C", "B", "A", "EX")


def _rank_enum(ranks: Sequence[str]) -> sa.Enum:
    return sa.Enum(*ranks, name="standardrank")


def upgrade() -> None:
    new_type = _rank_enum(RANKS)
    old_type = _rank_enum(OLD_RANKS)
    op.alter_column(
        "characters",
        "rank",
        existing_type=old_type,
        type_=new_type,
        existing_nullable=False,
    )
    op.alter_column(
        "characterabilities",
        "rank",
        existing_type=old_type,
        type_=new_type,
        existing_nullable=False,
    )

    connection = op.get_bind()
    abilities = sa.table(
        "characterabilities",
        sa.column("rank", sa.String()),
        sa.column("next_rank_experience", sa.Integer()),
    )
    for rank, threshold in RANK_EXPERIENCE.items():
        connection.execute(
            abilities.update()
            .where(abilities.c.rank == rank)
            .values(next_rank_experience=threshold)
        )

    characters = sa.table(
        "characters",
        sa.column("id", sa.Integer()),
        sa.column("characteristics", sa.JSON()),
    )
    for row in connection.execute(sa.select(characters.c.id, characters.c.characteristics)):
        characteristics = row.characteristics or {}
        changed = False
        for stat in characteristics.values():
            rank = stat.get("rank")
            if rank in RANK_EXPERIENCE:
                stat["next_rank_experience"] = RANK_EXPERIENCE[rank]
                changed = True
        if changed:
            connection.execute(
                characters.update()
                .where(characters.c.id == row.id)
                .values(characteristics=characteristics)
            )


def downgrade() -> None:
    connection = op.get_bind()
    rank_mapping = {
        "F": "E",
        "B-": "B",
        "B+": "B",
        "A-": "A",
        "A+": "A",
        "A++": "A",
        "S-": "EX",
        "S": "EX",
        "S+": "EX",
    }

    for old_rank, new_rank in rank_mapping.items():
        for table_name in ("characters", "characterabilities"):
            table = sa.table(table_name, sa.column("rank", sa.String()))
            connection.execute(
                table.update()
                .where(table.c.rank == old_rank)
                .values(rank=new_rank)
            )

    for table_name in ("characters", "characterabilities"):
        table = sa.table(
            table_name,
            sa.column("next_rank_experience", sa.Integer()),
        )
        connection.execute(table.update().values(next_rank_experience=100))

    characters = sa.table(
        "characters",
        sa.column("id", sa.Integer()),
        sa.column("characteristics", sa.JSON()),
    )
    for row in connection.execute(sa.select(characters.c.id, characters.c.characteristics)):
        characteristics = row.characteristics or {}
        changed = False
        for stat in characteristics.values():
            rank = stat.get("rank")
            if rank in rank_mapping:
                stat["rank"] = rank_mapping[rank]
                changed = True
            if rank in RANK_EXPERIENCE:
                stat["next_rank_experience"] = 100
                changed = True
        if changed:
            connection.execute(
                characters.update()
                .where(characters.c.id == row.id)
                .values(characteristics=characteristics)
            )

    new_type = _rank_enum(RANKS)
    old_type = _rank_enum(OLD_RANKS)
    op.alter_column(
        "characters",
        "rank",
        existing_type=new_type,
        type_=old_type,
        existing_nullable=False,
    )
    op.alter_column(
        "characterabilities",
        "rank",
        existing_type=new_type,
        type_=old_type,
        existing_nullable=False,
    )
