"""Recalculate character ranks and fix ability EXP thresholds.

Revision ID: c3d4e5f6a7b8
Revises: b2c3d4e5f6a7
Create Date: 2026-11-28 20:25:00
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "c3d4e5f6a7b8"
down_revision: Union[str, Sequence[str], None] = "b2c3d4e5f6a7"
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


def upgrade() -> None:
    connection = op.get_bind()
    characters = sa.table(
        "characters",
        sa.column("id", sa.Integer()),
        sa.column("characteristics", sa.JSON()),
        sa.column("rank", sa.String()),
        sa.column("experience", sa.Integer()),
        sa.column("next_rank_experience", sa.Integer()),
    )
    rank_ids: dict[str, list[int]] = {rank: [] for rank in RANKS}

    for row in connection.execute(
        sa.select(characters.c.id, characters.c.characteristics)
    ):
        characteristics = row.characteristics or {}
        rank_indices = [
            RANKS.index(stat["rank"])
            for stat in characteristics.values()
            if stat.get("rank") in RANKS
        ]
        if rank_indices:
            average_index = int(sum(rank_indices) / len(rank_indices) + 0.5)
        else:
            average_index = 0
        rank_ids[RANKS[average_index]].append(row.id)

    for rank, character_ids in rank_ids.items():
        if character_ids:
            connection.execute(
                characters.update()
                .where(characters.c.id.in_(character_ids))
                .values(rank=rank, experience=0, next_rank_experience=0)
            )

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


def downgrade() -> None:
    pass
