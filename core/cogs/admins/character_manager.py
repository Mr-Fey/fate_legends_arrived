import disnake
from bot import Bot
from disnake.ext import commands
from disnake import OptionChoice
from disnake.i18n import Localised

from db.models import Character
from settings import conf
from utils.character_config import build_characteristics, get_character_class_for_race
from utils.enums import CharacterRace, StandardRank
from utils.localization import translate


RACE_CHOICES = [
    OptionChoice(
        name=Localised(
            race["value"],
            data=race["labels"],
        ),
        value=race["value"],
    )
    for race in conf.character_settings["races"].values()
]
STAT_RANK_CHOICES = conf.character_settings["ranks_standard"]
ABILITY_RANK_CHOICES = conf.character_settings["ranks_standard"]


def _localized_name(key: str, fallback: str, locale: object) -> str:
    translated = translate(key, locale)
    return fallback if translated == key else translated


def _character_summary(character: Character, locale: object) -> str:
    race = translate(f"character_race_{character.race.name}", locale)
    character_class = (
        translate(f"character_class_{character.character_class.name}", locale)
        if character.character_class
        else translate("character_not_set", locale)
    )
    stats = ", ".join(
        f"{_localized_name(f'character_stat_{name.lower()}', name, locale)}: "
        f"{data.get('rank', conf.character_settings['ranks_standard'][0])}"
        for name, data in character.characteristics.items()
    ) or translate("character_none", locale)
    abilities = ", ".join(
        f"{ability.name} [{ability.rank.value}] (ID {ability.id})"
        for ability in character.abilities
    ) or translate("character_none", locale)
    return translate(
        "character_admin_summary",
        locale,
        slot=character.index + 1,
        name=character.name,
        race=race,
        character_class=character_class,
        rank=character.rank.value,
        stats=stats,
        abilities=abilities,
    )


class CharacterManagerCog(commands.Cog):
    def __init__(self, bot: Bot) -> None:
        self.bot = bot

    async def _character_slot_options(
        self,
        inter: disnake.AppCmdInter,
        user_input: str,
    ) -> list[OptionChoice]:
        if not inter.author.guild_permissions.administrator:
            return []

        member = inter.filled_options.get("member")
        if member is None:
            return []

        member_id = getattr(member, "id", member)
        try:
            member_id = int(member_id)
        except (TypeError, ValueError):
            return []

        search = user_input.casefold().strip()
        characters = await self.bot.db.get_user_characters(member_id)
        choices = []
        for character in characters:
            slot = character.index + 1
            name = f"{slot}: {character.name}"
            if search and search not in name.casefold():
                continue
            choices.append(OptionChoice(name=name[:100], value=slot))
        return choices[:25]

    @commands.slash_command(
        name="character",
        description=Localised(
            "Character management tools for staff",
            key="character_admin_description",
        ),
    )
    async def character_manager(self, inter: disnake.AppCmdInter) -> None:
        pass

    @character_manager.sub_command(
        name="create",
        description=Localised("Create a user's character", key="character_admin_create_description"),
    )
    @commands.has_permissions(administrator=True)
    async def create_character(
        self,
        inter: disnake.AppCmdInter,
        member: disnake.Member = commands.Param(
            description=Localised(
                "Member whose character to manage",
                key="character_admin_member_arg_description",
            )
        ),
        name: str = commands.Param(
            description=Localised(
                "Name of the character",
                key="character_admin_name_arg_description",
            )
        ),
        race: str = commands.Param(
            choices=RACE_CHOICES,
            description=Localised("Character's race", key="character_admin_race_arg_description"),
        ),
        school: str | None = commands.Param(
            default=None,
            description=Localised("Character's school", key="character_admin_school_arg_description"),
        ),
        clan: str | None = commands.Param(
            default=None,
            description=Localised("Character's clan", key="character_admin_clan_arg_description"),
        ),
    ) -> None:
        await inter.response.defer(ephemeral=True)
        name = name.strip()
        if not name or len(name) > 32:
            return await inter.edit_original_response(
                content=translate("character_admin_invalid_name", inter.locale)
            )
        if any(value is not None and len(value) > 32 for value in (school, clan)):
            return await inter.edit_original_response(
                content=translate("character_admin_invalid_school_clan", inter.locale)
            )

        user = await self.bot.db.create_or_get_user(id=member.id, quartz=1)
        if len(user.characters) >= 2: 
            return await inter.edit_original_response(
                translate("character_admin_max_characters", inter.locale, member=member.mention), 
                ephemeral=True,
            )
        selected_race = CharacterRace(race)
        selected_class = get_character_class_for_race(selected_race)
        character = await self.bot.db.create_character(
            user_id=member.id,
            name=name,
            race=selected_race,
            character_class=selected_class,
            school=school,
            clan=clan,
            characteristics=build_characteristics(selected_race),
            banners=[],
        )
        await inter.edit_original_response(
            content=translate(
                "character_admin_created",
                inter.locale,
                name=character.name,
                member=member.mention,
                slot=character.index + 1,
            )
        )

    @character_manager.sub_command(
        name="edit",
        description=Localised("Edit a character's details", key="character_admin_edit_description"),
    )
    @commands.has_permissions(administrator=True)
    async def edit_character(
        self,
        inter: disnake.AppCmdInter,
        member: disnake.Member = commands.Param(
            description=Localised(
                "Member whose character to manage",
                key="character_admin_member_arg_description",
            )
        ),
        character_slot: int = commands.Param(
            name="character_slot",
            description=Localised(
                "Character slot to manage; choose from the suggestions",
                key="character_admin_character_slot_arg_description",
            ),
        ),
        name: str | None = commands.Param(
            default=None,
            description=Localised(
                "New name for the character",
                key="character_admin_name_arg_description",
            ),
        ),
        race: str | None = commands.Param(
            default=None,
            choices=RACE_CHOICES,
            description=Localised("Character's race", key="character_admin_race_arg_description"),
        ),
        school: str | None = commands.Param(
            default=None,
            description=Localised("Character's school", key="character_admin_school_arg_description"),
        ),
        clan: str | None = commands.Param(
            default=None,
            description=Localised("Character's clan", key="character_admin_clan_arg_description"),
        ),
    ) -> None:
        await inter.response.defer(ephemeral=True)
        if character_slot < 1:
            return await inter.edit_original_response(
                content=translate("character_admin_invalid_slot", inter.locale)
            )

        updates = {}
        if name is not None:
            name = name.strip()
            if not name or len(name) > 32:
                return await inter.edit_original_response(
                    content=translate("character_admin_invalid_name", inter.locale)
                )
            updates["name"] = name
        if race is not None:
            selected_race = CharacterRace(race)
            selected_class = get_character_class_for_race(selected_race)
            current_character = await self.bot.db.get_user_character(
                member.id,
                character_slot - 1,
            )
            if current_character is None:
                return await inter.edit_original_response(
                    content=translate("character_admin_not_found", inter.locale)
                )
            new_characteristics = build_characteristics(selected_race)
            for stat_name, stat_data in new_characteristics.items():
                if stat_name in current_character.characteristics:
                    old_data = current_character.characteristics[stat_name]
                    stat_data.update({
                        key: old_data[key]
                        for key in ("rank", "rank_bonus", "experience", "next_rank_experience")
                        if key in old_data
                    })
            updates["race"] = selected_race
            updates["character_class"] = selected_class
            updates["characteristics"] = new_characteristics
        for field, value in (("school", school), ("clan", clan)):
            if value is not None:
                value = value.strip()
                if len(value) > 32:
                    return await inter.edit_original_response(
                        content=translate("character_admin_invalid_school_clan", inter.locale)
                    )
                updates[field] = value or None

        if not updates:
            return await inter.edit_original_response(
                content=translate("character_admin_no_edit_fields", inter.locale)
            )

        character = await self.bot.db.update_user_character(
            member.id,
            character_slot - 1,
            **updates,
        )
        if character is None:
            return await inter.edit_original_response(
                content=translate("character_admin_not_found", inter.locale)
            )
        await inter.edit_original_response(
            content=translate(
                "character_admin_updated",
                inter.locale,
                name=character.name,
                member=member.mention,
            )
        )

    @character_manager.sub_command(
        name="list",
        description=Localised("List a user's characters", key="character_admin_list_description"),
    )
    @commands.has_permissions(administrator=True)
    async def list_characters(
        self,
        inter: disnake.AppCmdInter,
        member: disnake.Member = commands.Param(
            description=Localised(
                "Member whose characters to list",
                key="character_admin_member_arg_description",
            )
        ),
    ) -> None:
        await inter.response.defer(ephemeral=True)
        characters = await self.bot.db.get_user_characters(member.id)
        if not characters:
            return await inter.edit_original_response(
                content=translate("character_admin_empty", inter.locale, member=member.mention)
            )

        description = "\n\n".join(
            _character_summary(character, inter.locale)
            for character in characters
        )
        await inter.edit_original_response(
            embed=disnake.Embed(
                title=translate(
                    "character_admin_list_title",
                    inter.locale,
                    member=member.display_name,
                ),
                description=description[:4000],
            )
        )

    @character_manager.sub_command(
        name="stat",
        description=Localised(
            "Set a character stat and its rank",
            key="character_admin_stat_description",
        ),
    )
    @commands.has_permissions(administrator=True)
    async def set_character_stat(
        self,
        inter: disnake.AppCmdInter,
        member: disnake.Member = commands.Param(
            description=Localised(
                "Member whose character to manage",
                key="character_admin_member_arg_description",
            )
        ),
        character_slot: int = commands.Param(
            name="character_slot",
            description=Localised(
                "Character slot to manage; choose from the suggestions",
                key="character_admin_character_slot_arg_description",
            ),
        ),
        stat_name: str = commands.Param(
            description=Localised(
                "Characteristic to update",
                key="character_admin_stat_name_arg_description",
            )
        ),
        rank: str = commands.Param(
            choices=STAT_RANK_CHOICES,
            description=Localised("Rank to set", key="character_admin_rank_arg_description"),
        ),
        rank_bonus: int = commands.Param(
            default=conf.character_settings["default_rank_bonus"],
            description=Localised(
                "Bonus added to the stat's rank",
                key="character_admin_rank_bonus_arg_description",
            ),
        ),
        experience: int = commands.Param(
            default=conf.character_settings["default_experience"],
            description=Localised(
                "Current experience value",
                key="character_admin_experience_arg_description",
            ),
        ),
        next_rank_experience: int | None = commands.Param(
            default=None,
            description=Localised(
                "Experience required for the next rank; uses the default when omitted",
                key="character_admin_next_experience_arg_description",
            ),
        ),
    ) -> None:
        await inter.response.defer(ephemeral=True)
        stat_name = stat_name.strip()
        if (
            character_slot < 1
            or not stat_name
            or len(stat_name) > 32
            or ":" in stat_name
        ):
            return await inter.edit_original_response(
                content=translate("character_admin_invalid_stat", inter.locale)
            )
        if experience < 0 or (
            next_rank_experience is not None and next_rank_experience < 0
        ):
            return await inter.edit_original_response(
                content=translate("character_admin_invalid_experience", inter.locale)
            )

        existing_character = await self.bot.db.get_user_character(
            member.id,
            character_slot - 1,
        )
        if existing_character is None:
            return await inter.edit_original_response(
                content=translate("character_admin_not_found", inter.locale)
            )
        if stat_name not in existing_character.characteristics:
            return await inter.edit_original_response(
                content=translate("character_admin_invalid_stat", inter.locale)
            )
        allowed_ranks = conf.character_settings["ranks_standard"]
        if rank not in allowed_ranks:
            return await inter.edit_original_response(
                content=translate(
                    "character_admin_invalid_rank_for_stat",
                    inter.locale,
                    ranks=", ".join(allowed_ranks),
                )
            )

        character = await self.bot.db.set_character_stat(
            member.id,
            character_slot - 1,
            stat_name,
            {
                "rank": rank,
                "rank_bonus": rank_bonus,
                "experience": experience,
                "next_rank_experience": (
                    next_rank_experience
                    if next_rank_experience is not None
                    else conf.character_settings["rank_experience_thresholds"].get(rank) or 0
                ),
            },
        )
        if character is None:
            return await inter.edit_original_response(
                content=translate("character_admin_not_found", inter.locale)
            )
        await inter.edit_original_response(
            content=translate(
                "character_admin_stat_updated",
                inter.locale,
                stat=_localized_name(
                    f"character_stat_{stat_name.lower()}",
                    stat_name,
                    inter.locale,
                ),
                name=character.name,
                rank=character.rank.value,
            )
        )

    @set_character_stat.autocomplete("stat_name")
    async def set_character_stat_autocomplete(
        self,
        inter: disnake.AppCmdInter,
        user_input: str,
    ) -> list[OptionChoice]:
        if not inter.author.guild_permissions.administrator:
            return []

        options = inter.filled_options
        member_value = options.get("member")
        character_slot_value = options.get("character_slot")
        if member_value is None or character_slot_value is None:
            return []

        member_id = getattr(member_value, "id", member_value)
        try:
            character_slot = int(character_slot_value)
            member_id = int(member_id)
        except (TypeError, ValueError):
            return []
        if character_slot < 1:
            return []

        character = await self.bot.db.get_user_character(
            member_id,
            character_slot - 1,
        )
        if character is None:
            return []

        search = user_input.casefold().strip()
        choices = []
        for stat_name in character.characteristics:
            localized_name = _localized_name(
                f"character_stat_{stat_name.lower()}",
                stat_name,
                inter.locale,
            )
            if (
                search
                and search not in stat_name.casefold()
                and search not in localized_name.casefold()
            ):
                continue
            choices.append(
                OptionChoice(
                    name=localized_name[:100],
                    value=stat_name,
                )
            )
        return choices[:25]

    @character_manager.sub_command(
        name="ability-add",
        description=Localised(
            "Add an ability to a character",
            key="character_admin_ability_add_description",
        ),
    )
    @commands.has_permissions(administrator=True)
    async def add_character_ability(
        self,
        inter: disnake.AppCmdInter,
        member: disnake.Member = commands.Param(
            description=Localised(
                "Member whose character to manage",
                key="character_admin_member_arg_description",
            )
        ),
        character_slot: int = commands.Param(
            name="character_slot",
            description=Localised(
                "Character slot to manage; choose from the suggestions",
                key="character_admin_character_slot_arg_description",
            ),
        ),
        name: str = commands.Param(
            description=Localised(
                "Name of the ability",
                key="character_admin_ability_name_arg_description",
            )
        ),
        rank: str = commands.Param(
            default=conf.character_settings["ranks_standard"][0],
            choices=ABILITY_RANK_CHOICES,
            description=Localised("Ability's rank", key="character_admin_rank_arg_description"),
        ),
        description: str | None = commands.Param(
            default=None,
            description=Localised(
                "Optional description of the ability",
                key="character_admin_ability_description_arg_description",
            ),
        ),
    ) -> None:
        await inter.response.defer(ephemeral=True)
        if character_slot < 1 or not name.strip() or len(name) > 64:
            return await inter.edit_original_response(
                content=translate("character_admin_invalid_ability", inter.locale)
            )

        ability = await self.bot.db.add_character_ability(
            member.id,
            character_slot - 1,
            name.strip(),
            StandardRank(rank),
            next_rank_experience=(
                conf.character_settings["rank_experience_thresholds"].get(rank) or 0
            ),
            description=description,
        )
        if ability is None:
            return await inter.edit_original_response(
                content=translate("character_admin_ability_exists_or_character_missing", inter.locale)
            )
        character = await self.bot.db.get_user_character(member.id, character_slot - 1)
        await inter.edit_original_response(
            content=translate(
                "character_admin_ability_added",
                inter.locale,
                ability=ability.name,
                ability_id=ability.id,
                name=character.name,
                rank=character.rank.value,
            )
        )

    @character_manager.sub_command(
        name="ability-set",
        description=Localised(
            "Set an ability's rank and experience",
            key="character_admin_ability_set_description",
        ),
    )
    @commands.has_permissions(administrator=True)
    async def set_character_ability(
        self,
        inter: disnake.AppCmdInter,
        member: disnake.Member = commands.Param(
            description=Localised(
                "Member whose character to manage",
                key="character_admin_member_arg_description",
            )
        ),
        character_slot: int = commands.Param(
            name="character_slot",
            description=Localised(
                "Character slot to manage; choose from the suggestions",
                key="character_admin_character_slot_arg_description",
            ),
        ),
        ability_id: int = commands.Param(
            description=Localised(
                "ID of the ability to update",
                key="character_admin_ability_id_arg_description",
            )
        ),
        rank: str = commands.Param(
            choices=ABILITY_RANK_CHOICES,
            description=Localised("Ability's rank", key="character_admin_rank_arg_description"),
        ),
        experience: int = commands.Param(
            default=conf.character_settings["default_experience"],
            description=Localised(
                "Current experience value",
                key="character_admin_experience_arg_description",
            ),
        ),
        next_rank_experience: int | None = commands.Param(
            default=None,
            description=Localised(
                "Experience required for the next rank; uses the default when omitted",
                key="character_admin_next_experience_arg_description",
            ),
        ),
    ) -> None:
        await inter.response.defer(ephemeral=True)
        if character_slot < 1 or ability_id < 1:
            return await inter.edit_original_response(
                content=translate("character_admin_invalid_slot_or_ability", inter.locale)
            )
        if experience < 0 or (
            next_rank_experience is not None and next_rank_experience < 0
        ):
            return await inter.edit_original_response(
                content=translate("character_admin_invalid_experience", inter.locale)
            )

        ability = await self.bot.db.set_character_ability(
            member.id,
            character_slot - 1,
            ability_id,
            StandardRank(rank),
            experience,
            (
                next_rank_experience
                if next_rank_experience is not None
                else conf.character_settings["rank_experience_thresholds"].get(rank) or 0
            ),
        )
        if ability is None:
            return await inter.edit_original_response(
                content=translate("character_admin_character_or_ability_missing", inter.locale)
            )
        character = await self.bot.db.get_user_character(member.id, character_slot - 1)
        await inter.edit_original_response(
            content=translate(
                "character_admin_ability_updated",
                inter.locale,
                ability=ability.name,
                name=character.name,
                rank=character.rank.value,
            )
        )

    @character_manager.sub_command(
        name="ability-remove",
        description=Localised("Remove an ability from a character", key="character_admin_ability_remove_description"),
    )
    @commands.has_permissions(administrator=True)
    async def remove_character_ability(
        self,
        inter: disnake.AppCmdInter,
        member: disnake.Member = commands.Param(
            description=Localised(
                "Member whose character to manage",
                key="character_admin_member_arg_description",
            )
        ),
        character_slot: int = commands.Param(
            name="character_slot",
            description=Localised(
                "Character slot to manage; choose from the suggestions",
                key="character_admin_character_slot_arg_description",
            ),
        ),
        ability_id: int = commands.Param(
            description=Localised(
                "ID of the ability to remove",
                key="character_admin_ability_id_arg_description",
            )
        ),
    ) -> None:
        await inter.response.defer(ephemeral=True)
        if character_slot < 1 or ability_id < 1:
            return await inter.edit_original_response(
                content=translate("character_admin_invalid_slot_or_ability", inter.locale)
            )
        removed = await self.bot.db.remove_character_ability(
            member.id,
            character_slot - 1,
            ability_id,
        )
        if not removed:
            return await inter.edit_original_response(
                content=translate("character_admin_character_or_ability_missing", inter.locale)
            )
        character = await self.bot.db.get_user_character(member.id, character_slot - 1)
        await inter.edit_original_response(
            content=translate(
                "character_admin_ability_removed",
                inter.locale,
                name=character.name,
                rank=character.rank.value,
            )
        )

    @character_manager.sub_command(
        name="delete",
        description=Localised("Delete a user's character", key="character_admin_delete_description"),
    )
    @commands.has_permissions(administrator=True)
    async def delete_character(
        self,
        inter: disnake.AppCmdInter,
        member: disnake.Member = commands.Param(
            description=Localised(
                "Member whose character to delete",
                key="character_admin_member_arg_description",
            )
        ),
        character_slot: int = commands.Param(
            name="character_slot",
            description=Localised(
                "Character slot to manage; choose from the suggestions",
                key="character_admin_character_slot_arg_description",
            ),
        ),
    ) -> None:
        await inter.response.defer(ephemeral=True)
        if character_slot < 1:
            return await inter.edit_original_response(
                content=translate("character_admin_invalid_slot", inter.locale)
            )

        character = await self.bot.db.get_user_character(member.id, character_slot - 1)
        if character is None:
            return await inter.edit_original_response(
                content=translate("character_admin_not_found", inter.locale)
            )
        await self.bot.db.delete_user_character(member.id, character_slot - 1)
        await inter.edit_original_response(
            content=translate(
                "character_admin_deleted",
                inter.locale,
                name=character.name,
                member=member.mention,
            )
        )

    @edit_character.autocomplete("character_slot")
    async def edit_character_slot_autocomplete(
        self,
        inter: disnake.AppCmdInter,
        user_input: str,
    ) -> list[OptionChoice]:
        return await self._character_slot_options(inter, user_input)

    @set_character_stat.autocomplete("character_slot")
    async def stat_character_slot_autocomplete(
        self,
        inter: disnake.AppCmdInter,
        user_input: str,
    ) -> list[OptionChoice]:
        return await self._character_slot_options(inter, user_input)

    @add_character_ability.autocomplete("character_slot")
    async def add_ability_character_slot_autocomplete(
        self,
        inter: disnake.AppCmdInter,
        user_input: str,
    ) -> list[OptionChoice]:
        return await self._character_slot_options(inter, user_input)

    @set_character_ability.autocomplete("character_slot")
    async def set_ability_character_slot_autocomplete(
        self,
        inter: disnake.AppCmdInter,
        user_input: str,
    ) -> list[OptionChoice]:
        return await self._character_slot_options(inter, user_input)

    @remove_character_ability.autocomplete("character_slot")
    async def remove_ability_character_slot_autocomplete(
        self,
        inter: disnake.AppCmdInter,
        user_input: str,
    ) -> list[OptionChoice]:
        return await self._character_slot_options(inter, user_input)

    @delete_character.autocomplete("character_slot")
    async def delete_character_slot_autocomplete(
        self,
        inter: disnake.AppCmdInter,
        user_input: str,
    ) -> list[OptionChoice]:
        return await self._character_slot_options(inter, user_input)


def setup(bot: Bot) -> None:
    bot.add_cog(CharacterManagerCog(bot))
