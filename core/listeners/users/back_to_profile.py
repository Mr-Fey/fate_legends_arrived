import disnake
from bot import Bot
from disnake.ext import commands

from utils.imgen import servants_image_generate
from utils.economy import get_yen_balance
from utils.injections import (
    Callback,
    callback_data_injection,
    custom_id_check,
)
from utils.localization import translate
from utils.templates import profile_template


class BackToProfileListener(commands.Cog):
    def __init__(self, bot: Bot) -> None:
        self.bot = bot

    @commands.Cog.listener(name="on_button_click")
    @custom_id_check("back_to_profile")
    @callback_data_injection()
    async def back_to_profile_listener(
        self,
        inter: disnake.MessageInteraction,
        callback: Callback,
    ) -> None:
        await inter.response.defer(ephemeral=True)

        if not callback.author_id or inter.author.id != callback.author_id:
            return await inter.send(
                translate("not_from_author_interaction_error", inter.locale),
                ephemeral=True,
            )

        user = await self.bot.db.create_or_get_user(id=inter.author.id)
        banner = await servants_image_generate(user.servants, user.banner_id)
        yens = await get_yen_balance(self.bot.client, inter.guild_id, user.id)
        await inter.edit_original_message(
            file=banner,
            components=profile_template(True, user, yens, locale=inter.locale),
            flags=disnake.MessageFlags(is_components_v2=True, ephemeral=user.is_inkognito),
        )


def setup(bot: Bot) -> None:
    bot.add_cog(BackToProfileListener(bot))