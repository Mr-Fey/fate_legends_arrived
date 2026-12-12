import disnake
from bot import Bot
from disnake.ext import commands

from utils.injections import Callback, callback_data_injection, custom_id_check
from utils.localization import translate
from utils.templates import (
    character_profile_template,
    character_recycle_servant_template,
    character_upgrade_template,
    characters_menu_template,
)

PROGRESSION_ERROR_KEYS = {
    "character_not_found": "character_progress_character_missing",
    "target_not_found": "character_progress_target_missing",
    "servant_not_found": "character_progress_servant_missing",
    "servant_class_not_supported": "character_progress_servant_unsupported",
    "grail_not_found": "character_progress_grail_missing",
    "max_rank": "character_progress_max_rank",
    "invalid_target": "character_progress_invalid_target",
}


class CharacterMenuListener(commands.Cog):
    def __init__(self, bot: Bot) -> None:
        self.bot = bot

    async def ensure_author(
        self,
        inter: disnake.MessageInteraction,
        author_id: int | None,
    ) -> bool:
        if not author_id or inter.author.id != author_id:
            await inter.send(
                translate("not_from_author_interaction_error", inter.locale),
                ephemeral=True,
            )
            return False
        return True

    @commands.Cog.listener(name="on_button_click")
    @custom_id_check("character_menu")
    @callback_data_injection()
    async def character_menu(
        self,
        inter: disnake.MessageInteraction,
        callback: Callback,
    ) -> None:
        await inter.response.defer(ephemeral=True)
        if not await self.ensure_author(inter, callback.author_id):
            return

        characters = await self.bot.db.get_user_characters(callback.author_id)
        await inter.edit_original_message(
            components=characters_menu_template(
                callback.author_id,
                characters,
                inter.locale,
            ),
            flags=disnake.MessageFlags(is_components_v2=True),
        )

    @commands.Cog.listener(name="on_dropdown")
    @custom_id_check("character_open")
    @callback_data_injection()
    async def character_open(
        self,
        inter: disnake.MessageInteraction,
        callback: Callback,
    ) -> None:
        await inter.response.defer(ephemeral=True)
        if not await self.ensure_author(inter, callback.author_id):
            return

        character_index = int(inter.data.values[0])
        character = await self.bot.db.get_user_character(
            callback.author_id,
            character_index,
        )
        if character is None:
            return

        await inter.edit_original_message(
            components=character_profile_template(character, locale=inter.locale),
            flags=disnake.MessageFlags(is_components_v2=True),
        )

    @commands.Cog.listener(name="on_button_click")
    @custom_id_check("character_profile")
    @callback_data_injection()
    async def character_profile(
        self,
        inter: disnake.MessageInteraction,
        callback: Callback,
    ) -> None:
        await inter.response.defer(ephemeral=True)
        if not await self.ensure_author(inter, callback.author_id):
            return

        character = await self.bot.db.get_user_character(
            callback.author_id,
            callback.value_id,
        )
        if character is not None:
            await inter.edit_original_message(
                components=character_profile_template(character, locale=inter.locale),
                flags=disnake.MessageFlags(is_components_v2=True),
            )

    @commands.Cog.listener(name="on_button_click")
    @custom_id_check("character_abilities_page")
    async def character_abilities_page(
        self,
        inter: disnake.MessageInteraction,
    ) -> None:
        await inter.response.defer(ephemeral=True)
        parts = inter.data.custom_id.split(":")
        user_id = int(parts[1])
        character_index = int(parts[2])
        page = int(parts[3])
        favorites_only = bool(int(parts[4])) if len(parts) > 4 else False
        if not await self.ensure_author(inter, user_id):
            return

        character = await self.bot.db.get_user_character(user_id, character_index)
        if character is not None:
            await inter.edit_original_message(
                components=character_profile_template(
                    character,
                    page,
                    favorites_only,
                    inter.locale,
                    show_abilities=True,
                ),
                flags=disnake.MessageFlags(is_components_v2=True),
            )

    @commands.Cog.listener(name="on_button_click")
    @custom_id_check("character_stats_page")
    async def character_stats_page(
        self,
        inter: disnake.MessageInteraction,
    ) -> None:
        await inter.response.defer(ephemeral=True)
        parts = inter.data.custom_id.split(":")
        user_id = int(parts[1])
        character_index = int(parts[2])
        page = int(parts[3])
        if not await self.ensure_author(inter, user_id):
            return

        character = await self.bot.db.get_user_character(user_id, character_index)
        if character is not None:
            await inter.edit_original_message(
                components=character_profile_template(
                    character,
                    locale=inter.locale,
                    stats_page=page,
                ),
                flags=disnake.MessageFlags(is_components_v2=True),
            )

    @commands.Cog.listener(name="on_button_click")
    @custom_id_check("character_abilities_view")
    async def character_abilities_view(
        self,
        inter: disnake.MessageInteraction,
    ) -> None:
        await inter.response.defer(ephemeral=True)
        parts = inter.data.custom_id.split(":")
        user_id = int(parts[1])
        character_index = int(parts[2])
        if not await self.ensure_author(inter, user_id):
            return

        character = await self.bot.db.get_user_character(user_id, character_index)
        if character is not None:
            await inter.edit_original_message(
                components=character_profile_template(
                    character,
                    locale=inter.locale,
                    show_abilities=True,
                ),
                flags=disnake.MessageFlags(is_components_v2=True),
            )

    @commands.Cog.listener(name="on_button_click")
    @custom_id_check("character_filter")
    async def character_filter(
        self,
        inter: disnake.MessageInteraction,
    ) -> None:
        await inter.response.defer(ephemeral=True)
        parts = inter.data.custom_id.split(":")
        user_id = int(parts[1])
        character_index = int(parts[2])
        favorites_only = bool(int(parts[3]))
        if not await self.ensure_author(inter, user_id):
            return

        character = await self.bot.db.get_user_character(user_id, character_index)
        if character is not None:
            await inter.edit_original_message(
                components=character_profile_template(
                    character,
                    favorites_only=favorites_only,
                    locale=inter.locale,
                    show_abilities=True,
                ),
                flags=disnake.MessageFlags(is_components_v2=True),
            )

    @commands.Cog.listener(name="on_button_click")
    @custom_id_check("character_upgrade_characteristic")
    async def upgrade_characteristic(
        self,
        inter: disnake.MessageInteraction,
    ) -> None:
        await inter.response.defer(ephemeral=True)
        parts = inter.data.custom_id.split(":", 4)
        user_id = int(parts[1])
        character_index = int(parts[2])
        characteristic_name = parts[3]
        if not await self.ensure_author(inter, user_id):
            return

        await inter.edit_original_message(
            components=character_upgrade_template(
                user_id,
                character_index,
                "characteristic",
                characteristic_name,
                inter.locale,
            ),
            flags=disnake.MessageFlags(is_components_v2=True),
        )

    @commands.Cog.listener(name="on_button_click")
    @custom_id_check("character_upgrade_ability")
    @callback_data_injection()
    async def upgrade_ability(
        self,
        inter: disnake.MessageInteraction,
        callback: Callback,
    ) -> None:
        await inter.response.defer(ephemeral=True)
        if not await self.ensure_author(inter, callback.author_id):
            return

        parts = inter.data.custom_id.split(":")
        character_index = int(parts[2])
        ability_id = int(parts[3])
        await inter.edit_original_message(
            components=character_upgrade_template(
                callback.author_id,
                character_index,
                "ability",
                ability_id,
                inter.locale,
            ),
            flags=disnake.MessageFlags(is_components_v2=True),
        )

    @commands.Cog.listener(name="on_button_click")
    @custom_id_check("character_recycle_servant")
    async def choose_servant_to_recycle(
        self,
        inter: disnake.MessageInteraction,
    ) -> None:
        parts = inter.data.custom_id.split(":", 4)
        if len(parts) != 5:
            return await inter.response.send_message(
                translate("character_progress_invalid_target", inter.locale),
                ephemeral=True,
            )
        user_id = int(parts[1])
        character_index = int(parts[2])
        target_type = parts[3]
        target_id = parts[4]
        if not await self.ensure_author(inter, user_id):
            return

        user = await self.bot.db.get_user(user_id)
        if user is None:
            return await inter.response.send_message(
                translate("character_progress_character_missing", inter.locale),
                ephemeral=True,
            )

        await inter.response.edit_message(
            components=character_recycle_servant_template(
                user_id,
                character_index,
                target_type,
                target_id,
                user.servants_slots,
                inter.locale,
            ),
            flags=disnake.MessageFlags(is_components_v2=True),
        )

    @commands.Cog.listener(name="on_dropdown")
    @custom_id_check("character_recycle_servant_select")
    async def recycle_selected_servant(
        self,
        inter: disnake.MessageInteraction,
    ) -> None:
        parts = inter.data.custom_id.split(":", 4)
        if len(parts) != 5 or not inter.data.values:
            return await inter.response.send_message(
                translate("character_progress_invalid_target", inter.locale),
                ephemeral=True,
            )
        user_id = int(parts[1])
        character_index = int(parts[2])
        target_type = parts[3]
        target_id = parts[4]
        if not await self.ensure_author(inter, user_id):
            return

        result = await self.bot.db.recycle_servant_for_character(
            user_id,
            character_index,
            target_type,
            target_id,
            int(inter.data.values[0]),
        )
        if result.error:
            key = PROGRESSION_ERROR_KEYS.get(
                result.error,
                "character_progress_invalid_target",
            )
            return await inter.response.send_message(
                translate(key, inter.locale),
                ephemeral=True,
            )
        if result.character is None or result.source_name is None:
            return await inter.response.send_message(
                translate("character_progress_invalid_target", inter.locale),
                ephemeral=True,
            )

        await inter.response.edit_message(
            components=character_profile_template(
                result.character,
                locale=inter.locale,
            ),
            flags=disnake.MessageFlags(is_components_v2=True),
        )
        if target_type == "characteristic":
            target_label = translate(
                f"character_stat_{target_id.lower()}",
                inter.locale,
            )
            if target_label.startswith("character_stat_"):
                target_label = target_id
        else:
            ability = next(
                (
                    ability
                    for ability in result.character.abilities
                    if str(ability.id) == str(target_id)
                ),
                None,
            )
            target_label = ability.name if ability is not None else target_id

        await inter.followup.send(
            translate(
                "character_progress_servant_success",
                inter.locale,
                servant=result.source_name,
                experience=result.experience,
                target=target_label,
                rank_before=result.rank_before,
                rank_after=result.rank_after,
                target_experience=result.target_experience,
                next_rank_experience=result.next_rank_experience,
            ),
            ephemeral=True,
        )

    @commands.Cog.listener(name="on_button_click")
    @custom_id_check("character_use_grail")
    async def use_grail(
        self,
        inter: disnake.MessageInteraction,
    ) -> None:
        parts = inter.data.custom_id.split(":", 4)
        if len(parts) != 5:
            return await inter.response.send_message(
                translate("character_progress_invalid_target", inter.locale),
                ephemeral=True,
            )
        user_id = int(parts[1])
        character_index = int(parts[2])
        target_type = parts[3]
        target_id = parts[4]
        if not await self.ensure_author(inter, user_id):
            return

        result = await self.bot.db.use_grail_for_character(
            user_id,
            character_index,
            target_type,
            target_id,
        )
        if result.error:
            key = PROGRESSION_ERROR_KEYS.get(
                result.error,
                "character_progress_invalid_target",
            )
            return await inter.response.send_message(
                translate(key, inter.locale),
                ephemeral=True,
            )
        if result.character is None:
            return await inter.response.send_message(
                translate("character_progress_invalid_target", inter.locale),
                ephemeral=True,
            )

        await inter.response.edit_message(
            components=character_profile_template(
                result.character,
                locale=inter.locale,
            ),
            flags=disnake.MessageFlags(is_components_v2=True),
        )
        if target_type == "characteristic":
            target_label = translate(
                f"character_stat_{target_id.lower()}",
                inter.locale,
            )
            if target_label.startswith("character_stat_"):
                target_label = target_id
        else:
            ability = next(
                (
                    ability
                    for ability in result.character.abilities
                    if str(ability.id) == str(target_id)
                ),
                None,
            )
            target_label = ability.name if ability is not None else target_id

        await inter.followup.send(
            translate(
                "character_progress_grail_success",
                inter.locale,
                target=target_label,
                rank_before=result.rank_before,
                rank_after=result.rank_after,
                ranks_gained=result.ranks_gained,
            ),
            ephemeral=True,
        )

    @commands.Cog.listener(name="on_button_click")
    @custom_id_check("character_favorite")
    @callback_data_injection()
    async def character_favorite(
        self,
        inter: disnake.MessageInteraction,
        callback: Callback,
    ) -> None:
        await inter.response.defer(ephemeral=True)
        if not await self.ensure_author(inter, callback.author_id):
            return

        parts = inter.data.custom_id.split(":")
        character_index = int(parts[2])
        ability_id = int(parts[3])
        await self.bot.db.toggle_character_ability_favorite(ability_id)

        character = await self.bot.db.get_user_character(
            callback.author_id,
            character_index,
        )
        if character is not None:
            await inter.edit_original_message(
                components=character_profile_template(
                    character,
                    locale=inter.locale,
                    show_abilities=True,
                ),
                flags=disnake.MessageFlags(is_components_v2=True),
            )


def setup(bot: Bot) -> None:
    bot.add_cog(CharacterMenuListener(bot))
