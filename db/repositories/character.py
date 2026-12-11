from dataclasses import dataclass
import sqlalchemy as sa
from typing import AsyncContextManager
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from db.models import Character, CharacterAbility, InventorySlot, Item, ServantSlot
from settings import conf
from utils.character_progression import (
    advance_with_experience,
    advance_with_grail,
    next_rank_experience,
    servant_recycling_experience,
)
from utils.enums import StandardRank


@dataclass
class CharacterProgressionResult:
    character: Character | None
    error: str | None = None
    experience: int = 0
    rank_before: str | None = None
    rank_after: str | None = None
    ranks_gained: int = 0
    target_experience: int = 0
    next_rank_experience: int = 0
    source_name: str | None = None


class CharacterRepo:
    def session(self) -> AsyncContextManager[AsyncSession]:
        ...

    async def _get_locked_character(
        self,
        session: AsyncSession,
        user_id: int,
        character_index: int,
    ) -> Character | None:
        result = await session.execute(
            sa.select(Character)
            .where(
                Character.user_id == user_id,
                Character.index == character_index,
            )
            .with_for_update()
        )
        return result.scalar_one_or_none()

    async def _advance_character_target(
        self,
        session: AsyncSession,
        character: Character,
        target_type: str,
        target_id: str | int,
        *,
        experience: int = 0,
        grail: bool = False,
    ) -> CharacterProgressionResult:
        if target_type == "characteristic":
            stat_data = character.characteristics.get(str(target_id))
            if stat_data is None:
                return CharacterProgressionResult(character, "target_not_found")
            old_rank = str(stat_data.get("rank", conf.character_settings["ranks_standard"][0]))
            old_experience = int(
                stat_data.get("experience", conf.character_settings["default_experience"])
            )
            if (
                old_rank not in conf.character_settings["ranks_standard"]
                or old_experience < 0
            ):
                return CharacterProgressionResult(character, "invalid_target")
            if grail:
                new_rank, new_experience, next_experience, ranks_gained = (
                    advance_with_grail(old_rank, old_experience)
                )
            else:
                if not next_rank_experience(old_rank):
                    return CharacterProgressionResult(character, "max_rank")
                new_rank, new_experience, next_experience, ranks_gained = (
                    advance_with_experience(old_rank, old_experience, experience)
                )

            characteristics = {
                name: dict(data)
                for name, data in character.characteristics.items()
            }
            characteristics[str(target_id)].update(
                rank=new_rank,
                experience=new_experience,
                next_rank_experience=next_experience,
            )
            character.characteristics = characteristics
        elif target_type == "ability":
            try:
                ability_id = int(target_id)
            except (TypeError, ValueError):
                return CharacterProgressionResult(character, "target_not_found")
            result = await session.execute(
                sa.select(CharacterAbility)
                .where(
                    CharacterAbility.character_id == character.id,
                    CharacterAbility.id == ability_id,
                )
                .with_for_update()
            )
            ability = result.scalar_one_or_none()
            if ability is None:
                return CharacterProgressionResult(character, "target_not_found")

            old_rank = ability.rank.value
            old_experience = ability.experience
            if (
                old_rank not in conf.character_settings["ranks_standard"]
                or old_experience < 0
            ):
                return CharacterProgressionResult(character, "invalid_target")
            if grail:
                new_rank, new_experience, next_experience, ranks_gained = (
                    advance_with_grail(old_rank, old_experience)
                )
            else:
                if not next_rank_experience(old_rank):
                    return CharacterProgressionResult(character, "max_rank")
                new_rank, new_experience, next_experience, ranks_gained = (
                    advance_with_experience(old_rank, old_experience, experience)
                )

            ability.rank = StandardRank(new_rank)
            ability.experience = new_experience
            ability.next_rank_experience = next_experience
        else:
            return CharacterProgressionResult(character, "invalid_target")

        character.update_rank()
        return CharacterProgressionResult(
            character=character,
            experience=experience,
            rank_before=old_rank,
            rank_after=new_rank,
            ranks_gained=ranks_gained,
            target_experience=new_experience,
            next_rank_experience=next_experience,
        )

    async def recycle_servant_for_character(
        self,
        user_id: int,
        character_index: int,
        target_type: str,
        target_id: str | int,
        servant_slot_index: int,
    ) -> CharacterProgressionResult:
        async with self.session() as session:
            character = await self._get_locked_character(
                session,
                user_id,
                character_index,
            )
            if character is None:
                return CharacterProgressionResult(None, "character_not_found")

            slot_result = await session.execute(
                sa.select(ServantSlot)
                .options(selectinload(ServantSlot.servant))
                .where(
                    ServantSlot.user_id == user_id,
                    ServantSlot.index == servant_slot_index,
                    ServantSlot.servant_id.is_not(None),
                )
                .with_for_update()
            )
            servant_slot = slot_result.scalar_one_or_none()
            if servant_slot is None or servant_slot.servant is None:
                return CharacterProgressionResult(character, "servant_not_found")

            amount = servant_recycling_experience(servant_slot.servant.name)
            if amount is None:
                return CharacterProgressionResult(character, "servant_class_not_supported")
            servant_name = servant_slot.servant.name

            result = await self._advance_character_target(
                session,
                character,
                target_type,
                target_id,
                experience=amount,
            )
            if result.error:
                return result

            servant_slot.servant_id = None
            servant_slot.image_url = None
            await session.commit()
            result.experience = amount
            result.source_name = servant_name
            return result

    async def use_grail_for_character(
        self,
        user_id: int,
        character_index: int,
        target_type: str,
        target_id: str | int,
    ) -> CharacterProgressionResult:
        async with self.session() as session:
            character = await self._get_locked_character(
                session,
                user_id,
                character_index,
            )
            if character is None:
                return CharacterProgressionResult(None, "character_not_found")

            item_result = await session.execute(
                sa.select(InventorySlot)
                .options(selectinload(InventorySlot.item))
                .where(
                    InventorySlot.user_id == user_id,
                    InventorySlot.item.has(
                        Item.name == conf.character_settings["grail_item_name"]
                    ),
                    InventorySlot.quantity > 0,
                )
                .order_by(InventorySlot.index)
                .with_for_update()
            )
            grail_slot = item_result.scalars().first()
            if grail_slot is None:
                return CharacterProgressionResult(character, "grail_not_found")

            result = await self._advance_character_target(
                session,
                character,
                target_type,
                target_id,
                grail=True,
            )
            if result.error:
                return result
            if result.ranks_gained == 0:
                return CharacterProgressionResult(character, "max_rank")

            if grail_slot.quantity <= 1:
                grail_slot.item_id = None
                grail_slot.quantity = 0
            else:
                grail_slot.quantity -= 1

            await session.commit()
            return result

    async def get_user_characters(self, user_id: int) -> list[Character]:
        stmt = (
            sa.select(Character)
            .where(Character.user_id == user_id)
            .order_by(Character.index)
        )
        async with self.session() as session:
            result = await session.execute(stmt)
            return list(result.scalars().all())

    async def get_user_character(
        self,
        user_id: int,
        character_index: int,
    ) -> Character | None:
        stmt = sa.select(Character).where(
            Character.user_id == user_id,
            Character.index == character_index,
        )
        async with self.session() as session:
            result = await session.execute(stmt)
            return result.scalar_one_or_none()

    async def create_character(self, user_id: int, **kwargs) -> Character:
        characters = await self.get_user_characters(user_id)
        character = Character(
            user_id=user_id,
            index=kwargs.pop(
                "index",
                max((character.index for character in characters), default=-1) + 1,
            ),
            **kwargs,
        )
        character.update_rank()
        async with self.session() as session:
            session.add(character)
            await session.flush()
            await session.commit()
            await session.refresh(character)
        return character

    async def set_character_stat(
        self,
        user_id: int,
        character_index: int,
        stat_name: str,
        stat_data: dict,
    ) -> Character | None:
        async with self.session() as session:
            result = await session.execute(
                sa.select(Character).where(
                    Character.user_id == user_id,
                    Character.index == character_index,
                )
            )
            character = result.scalar_one_or_none()
            if character is None:
                return None

            characteristics = {
                name: dict(data)
                for name, data in character.characteristics.items()
            }
            existing_stat = characteristics.get(stat_name, {})
            if "description_key" in existing_stat and "description_key" not in stat_data:
                stat_data = {
                    **stat_data,
                    "description_key": existing_stat["description_key"],
                }
            characteristics[stat_name] = stat_data
            character.characteristics = characteristics
            character.update_rank()
            await session.commit()
            return character

    async def add_character_ability(
        self,
        user_id: int,
        character_index: int,
        name: str,
        rank: StandardRank,
        experience: int = conf.character_settings["default_experience"],
        next_rank_experience: int | None = None,
        description: str | None = None,
    ) -> CharacterAbility | None:
        async with self.session() as session:
            result = await session.execute(
                sa.select(Character).where(
                    Character.user_id == user_id,
                    Character.index == character_index,
                )
            )
            character = result.scalar_one_or_none()
            if character is None:
                return None
            if any(
                ability.name.casefold() == name.casefold()
                for ability in character.abilities
            ):
                return None

            ability = CharacterAbility(
                character_id=character.id,
                name=name,
                rank=rank,
                experience=experience,
                next_rank_experience=(
                    next_rank_experience
                    if next_rank_experience is not None
                    else conf.character_settings["rank_experience_thresholds"].get(
                        rank.value
                    ) or 0
                ),
                description=description,
            )
            session.add(ability)
            character.abilities.append(ability)
            character.update_rank()
            await session.commit()
            await session.refresh(ability)
            return ability

    async def set_character_ability(
        self,
        user_id: int,
        character_index: int,
        ability_id: int,
        rank: StandardRank,
        experience: int,
        next_rank_experience: int,
    ) -> CharacterAbility | None:
        async with self.session() as session:
            result = await session.execute(
                sa.select(Character).where(
                    Character.user_id == user_id,
                    Character.index == character_index,
                )
            )
            character = result.scalar_one_or_none()
            if character is None:
                return None

            ability = next(
                (item for item in character.abilities if item.id == ability_id),
                None,
            )
            if ability is None:
                return None

            ability.rank = rank
            ability.experience = experience
            ability.next_rank_experience = next_rank_experience
            character.update_rank()
            await session.commit()
            return ability

    async def remove_character_ability(
        self,
        user_id: int,
        character_index: int,
        ability_id: int,
    ) -> bool:
        async with self.session() as session:
            result = await session.execute(
                sa.select(Character).where(
                    Character.user_id == user_id,
                    Character.index == character_index,
                )
            )
            character = result.scalar_one_or_none()
            if character is None:
                return False

            ability = next(
                (item for item in character.abilities if item.id == ability_id),
                None,
            )
            if ability is None:
                return False

            character.abilities.remove(ability)
            await session.delete(ability)
            character.update_rank()
            await session.commit()
            return True

    async def delete_user_character(
        self,
        user_id: int,
        character_index: int,
    ) -> bool:
        async with self.session() as session:
            result = await session.execute(
                sa.select(Character).where(
                    Character.user_id == user_id,
                    Character.index == character_index,
                )
            )
            character = result.scalar_one_or_none()
            if character is None:
                return False

            await session.delete(character)
            await session.commit()
            return True

    async def update_user_character(
        self,
        user_id: int,
        character_index: int,
        **values,
    ) -> Character | None:
        allowed_fields = {
            "name",
            "race",
            "character_class",
            "characteristics",
            "school",
            "clan",
        }
        if not values or values.keys() - allowed_fields:
            raise ValueError("Only character metadata fields can be updated")

        async with self.session() as session:
            result = await session.execute(
                sa.select(Character).where(
                    Character.user_id == user_id,
                    Character.index == character_index,
                )
            )
            character = result.scalar_one_or_none()
            if character is None:
                return None

            for field, value in values.items():
                setattr(character, field, value)
            if "characteristics" in values:
                character.update_rank()
            await session.commit()
            return character

    async def toggle_character_ability_favorite(
        self,
        ability_id: int,
    ) -> CharacterAbility | None:
        async with self.session() as session:
            result = await session.execute(
                sa.select(CharacterAbility).where(CharacterAbility.id == ability_id)
            )
            ability = result.scalar_one_or_none()
            if ability is None:
                return None

            ability.is_favorite = not ability.is_favorite
            await session.commit()
            await session.refresh(ability)
            return ability
