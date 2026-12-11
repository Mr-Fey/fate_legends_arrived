import random
import disnake
from bot import Bot
from disnake.ext import commands
from datetime import datetime, timedelta, timezone

from utils.localization import translate
from utils.templates import summon_servant_final_template
from utils.injections import (
    Callback, 
    custom_id_check, 
    callback_data_injection,
)


class ServantControlListener(commands.Cog):
    def __init__(self, bot: Bot) -> None:
        self.bot = bot

    def is_expired(
        self, 
        inter: disnake.MessageInteraction, 
    ) -> bool: 
        message = inter.message
        timeout = datetime.now(timezone.utc) - message.edited_at or message.created_at
        return timeout > timedelta(minutes=5)

    @commands.Cog.listener(name="on_button_click")
    @custom_id_check("save_servant")
    @callback_data_injection()
    async def save_servant(
        self,
        inter: disnake.MessageInteraction,
        callback: Callback, 
    ) -> None:
        await inter.response.defer(ephemeral=True)

        if self.is_expired(inter):
            return await inter.send(
                translate("expired_error", inter.locale),
                ephemeral=True,
            )
        
        if not callback.author_id or inter.author.id != callback.author_id:
            return await inter.send(
                translate("not_from_author_interaction_error", inter.locale),
                ephemeral=True,
            )
        if callback.value_id is None:
            return await inter.send(
                translate("unknown_error", inter.locale), 
                ephemeral=True, 
            )

        user = await self.bot.db.get_user(callback.author_id)
        if user is None:
            return await inter.send(
                translate("unknown_error", inter.locale),
                ephemeral=True,
            )
        if user.len_free_servants_slots < 1: 
            return await inter.send(
                translate("no_free_servants_slots_error", inter.locale), 
                ephemeral=True, 
            )

        servant = await self.bot.db.get_servant_by_id(callback.value_id)
        if servant is None:
            return await inter.send(
                translate("unknown_error", inter.locale),
                ephemeral=True,
            )
        image_url = random.choice(servant.banners) if servant.banners else None
        await self.bot.db.update_user_servant_slot(
            user_id=user.id, 
            slot_index=user.free_servants_slots[0].index,
            servant_id=callback.value_id,
            image_url=image_url, 
        )
        await inter.edit_original_message(
            components=summon_servant_final_template(
                inter.author.id,
                servant,
                True,
                inter.locale,
            ),
            flags=disnake.MessageFlags(is_components_v2=True), 
        )

    @commands.Cog.listener(name="on_button_click")
    @custom_id_check("sell_servant")
    @callback_data_injection()
    async def sell_servant(
        self,
        inter: disnake.MessageInteraction,
        callback: Callback, 
    ) -> None:
        await inter.response.defer(ephemeral=True)

        if self.is_expired(inter):
            return await inter.send(
                translate("expired_error", inter.locale),
                ephemeral=True,
            )

        if not callback.author_id or inter.author.id != callback.author_id:
            return await inter.send(
                translate("not_from_author_interaction_error", inter.locale),
                ephemeral=True,
            )
        if callback.value_id is None:
            return await inter.send(
                translate("unknown_error", inter.locale), 
                ephemeral=True, 
            )

        user = await self.bot.db.get_user(callback.author_id)
        if user is None:
            return await inter.send(
                translate("unknown_error", inter.locale),
                ephemeral=True,
            )
        if user.len_free_servants_slots < 1: 
            return await inter.send(
                translate("no_free_servants_slots_for_sell_error", inter.locale), 
                ephemeral=True, 
            )

        servant = await self.bot.db.get_servant_by_id(callback.value_id)
        if servant is None:
            return await inter.send(
                translate("unknown_error", inter.locale),
                ephemeral=True,
            )
        await self.bot.db.update_user_money(
            user_id=user.id, 
            type="quartz", #TODO временно 
            delta=+servant.price
        )
        await inter.edit_original_message(
            components=summon_servant_final_template(
                inter.author.id,
                servant,
                False,
                inter.locale,
            ),
            flags=disnake.MessageFlags(is_components_v2=True), 
        )


def setup(bot: Bot) -> None:
    bot.add_cog(ServantControlListener(bot))
