import sqlalchemy as sa
from typing import Any, Dict, List, Optional, TYPE_CHECKING
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import BaseModel
from settings import conf
from utils.enums import (
    CharacterClass,
    CharacterRace,
    StandardRank,
)

if TYPE_CHECKING:
    from .user import User


class Character(BaseModel):
    __table_args__ = (
        sa.UniqueConstraint("user_id", "index", name="uq_user_character_index"),
    )

    id: Mapped[int] = mapped_column(sa.Integer(), primary_key=True, autoincrement=True)
    index: Mapped[int] = mapped_column(sa.Integer(), nullable=False)
    name: Mapped[str] = mapped_column(sa.String(32), nullable=False)
    race: Mapped[CharacterRace] = mapped_column(
        sa.Enum(CharacterRace, values_callable=lambda enum: [item.value for item in enum]),
        nullable=False,
    )
    character_class: Mapped[Optional[CharacterClass]] = mapped_column(
        sa.Enum(CharacterClass, values_callable=lambda enum: [item.value for item in enum]),
        nullable=True,
    )
    rank: Mapped[StandardRank] = mapped_column(
        sa.Enum(StandardRank, values_callable=lambda enum: [item.value for item in enum]),
        default=StandardRank(conf.character_settings["ranks_standard"][0]),
        nullable=False,
    )
    experience: Mapped[int] = mapped_column(
        sa.Integer(),
        default=conf.character_settings["default_experience"],
        nullable=False,
    )
    next_rank_experience: Mapped[int] = mapped_column(
        sa.Integer(),
        default=0,
        nullable=False,
    )

    school: Mapped[Optional[str]] = mapped_column(sa.String(32), nullable=True)
    clan: Mapped[Optional[str]] = mapped_column(sa.String(32), nullable=True)
    characteristics: Mapped[Dict[str, Dict[str, Any]]] = mapped_column(
        sa.JSON(),
        default=dict,
        nullable=False,
    )

    description: Mapped[Optional[str]] = mapped_column(sa.Text(), nullable=True)
    full_description: Mapped[Optional[str]] = mapped_column(sa.Text(), nullable=True)
    banners: Mapped[List[str]] = mapped_column(sa.JSON(), default=list, nullable=False)
    icon: Mapped[Optional[str]] = mapped_column(sa.Text(), nullable=True)

    user_id: Mapped[int] = mapped_column(
        sa.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    user: Mapped["User"] = relationship(
        "User",
        back_populates="characters",
        lazy="selectin",
    )
    abilities: Mapped[List["CharacterAbility"]] = relationship(
        "CharacterAbility",
        back_populates="character",
        cascade="all, delete-orphan",
        lazy="selectin",
    )

    @property
    def has_hard_caps(self) -> bool:
        if self.character_class is None:
            return False
        return bool(
            conf.character_settings["classes"][self.character_class.value]["has_hard_caps"]
        )

    def calculate_rank(self) -> StandardRank:
        ranks = [
            str(
                self.characteristics.get(name, {}).get(
                    "rank",
                    conf.character_settings["ranks_standard"][0],
                )
            )
            for name in self.characteristics
        ]
        rank_order = conf.character_settings["ranks_standard"]
        rank_indices = [rank_order.index(rank) for rank in ranks if rank in rank_order]
        if not rank_indices:
            return StandardRank(conf.character_settings["ranks_standard"][0])

        average_rank_index = int(sum(rank_indices) / len(rank_indices) + 0.5)
        return StandardRank(rank_order[average_rank_index])

    def update_rank(self) -> StandardRank:
        self.rank = self.calculate_rank()
        return self.rank


def _ability_next_rank_experience_default(context: Any) -> int:
    rank = context.get_current_parameters().get("rank")
    if isinstance(rank, StandardRank):
        rank = rank.value
    rank = rank or conf.character_settings["ranks_standard"][0]
    return conf.character_settings["rank_experience_thresholds"].get(rank) or 0


class CharacterAbility(BaseModel):
    __tablename__ = "characterabilities"

    __table_args__ = (
        sa.UniqueConstraint("character_id", "name", name="uq_character_ability_name"),
    )

    id: Mapped[int] = mapped_column(sa.Integer(), primary_key=True, autoincrement=True)
    character_id: Mapped[int] = mapped_column(
        sa.ForeignKey("characters.id", ondelete="CASCADE"),
        nullable=False,
    )
    name: Mapped[str] = mapped_column(sa.String(64), nullable=False)
    rank: Mapped[StandardRank] = mapped_column(
        sa.Enum(StandardRank, values_callable=lambda enum: [item.value for item in enum]),
        default=StandardRank(conf.character_settings["ranks_standard"][0]),
        nullable=False,
    )
    experience: Mapped[int] = mapped_column(
        sa.Integer(),
        default=conf.character_settings["default_experience"],
        nullable=False,
    )
    next_rank_experience: Mapped[int] = mapped_column(
        sa.Integer(),
        default=_ability_next_rank_experience_default,
        nullable=False,
    )
    is_favorite: Mapped[bool] = mapped_column(sa.Boolean(), default=False, nullable=False)
    description: Mapped[Optional[str]] = mapped_column(sa.Text(), nullable=True)

    character: Mapped["Character"] = relationship(
        "Character",
        back_populates="abilities",
        lazy="selectin",
    )
