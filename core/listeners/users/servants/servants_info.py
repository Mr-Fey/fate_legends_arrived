import disnake
from bot import Bot
from disnake.ext import commands

from utils.injections import (
    Callback,
    callback_data_injection,
    custom_id_check,
)
from utils.localization import translate
from utils.templates import servant_info_template


class ServantInfoListener(commands.Cog):
    def __init__(self, bot: Bot) -> None:
        self.bot = bot

    @commands.Cog.listener(name="on_dropdown")
    @custom_id_check("servant_info")
    @callback_data_injection()
    async def servant_info_listener(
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

        value = inter.values[0].split(":")
        servant_id = value[0]
        if not servant_id.isdigit():
            await self.bot.log(
                "‼‼",
                "Servant Info Error: Problem with ID",
                sep="\n",
            )
            return await inter.send(
                translate("unknown_error", inter.locale),
                ephemeral=True,
            )

        servant = await self.bot.db.get_servant_by_id(servant_id)
        await inter.send(
            components=servant_info_template(servant),
            flags=disnake.MessageFlags(is_components_v2=True),
            ephemeral=True,
        )


def setup(bot: Bot) -> None:
    bot.add_cog(ServantInfoListener(bot))
