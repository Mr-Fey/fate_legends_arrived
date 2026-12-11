import disnake
from bot import Bot
from disnake.ext import commands

from collections import defaultdict
from utils.templates import edit_member_quartz_template 
from utils.localization import translate
from utils.injections import (
    Callback,
    custom_id_check, 
    callback_data_injection,
)


class editMemberQuartzListener(commands.Cog):
    def __init__(self, bot: Bot) -> None:
        self.bot = bot
        self.data = defaultdict(dict)

    @commands.Cog.listener(name="on_dropdown")
    @custom_id_check("edit_member_quartz_user")
    @callback_data_injection()
    async def edit_member_quartz_user(
        self, 
        inter: disnake.MessageInteraction, 
        callback: Callback,
    ): 
        await inter.response.defer(ephemeral=True)
        if not callback.author_id or inter.author.id != callback.author_id:
            return await inter.send(
                translate("not_from_author_interaction_error", inter.locale),
                ephemeral=True,
            )
        self.data[f"{inter.message.id}"]["user_id"] = inter.values[0] 

    @commands.Cog.listener(name="on_dropdown")
    @custom_id_check("edit_member_quartz_type")
    @callback_data_injection()
    async def edit_member_quartz_type(
        self, 
        inter: disnake.MessageInteraction, 
        callback: Callback,
    ): 
        await inter.response.defer(ephemeral=True)
        if not callback.author_id or inter.author.id != callback.author_id:
            return await inter.send(
                translate("not_from_author_interaction_error", inter.locale),
                ephemeral=True,
            )
        self.data[f"{inter.message.id}"]["quartz_type"] = inter.values[0] 

    @commands.Cog.listener(name="on_dropdown")
    @custom_id_check("edit_member_quartz_value")
    @callback_data_injection()
    async def edit_member_quartz_value(
        self, 
        inter: disnake.MessageInteraction, 
        callback: Callback,
    ): 
        await inter.response.defer(ephemeral=True)
        if not callback.author_id or inter.author.id != callback.author_id:
            return await inter.send(
                translate("not_from_author_interaction_error", inter.locale),
                ephemeral=True,
            )
        self.data[f"{inter.message.id}"]["value"] = inter.values[0] 

    @commands.Cog.listener(name="on_dropdown")
    @custom_id_check("edit_member_quartz_request")
    @callback_data_injection()
    async def edit_member_quartz_request(
        self, 
        inter: disnake.MessageInteraction, 
        callback: Callback,
    ): 
        await inter.response.defer(ephemeral=True)
        if not callback.author_id or inter.author.id != callback.author_id:
            return await inter.send(
                translate("not_from_author_interaction_error", inter.locale),
                ephemeral=True,
            )
        self.data[f"{inter.message.id}"]["request"] = inter.values[0] 

    @commands.Cog.listener(name="on_button_click")
    @custom_id_check("edit_member_quartz_confirm")
    @callback_data_injection()
    async def listener_name_listener(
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

        data = self.data[str(inter.message.id)]
        user_id = int(data.get("user_id", 0))
        quartz_type = data.get("quartz_type")
        request = data.get("request")
        pre_value = int(data.get("value", 0))
        value = -pre_value if request == "remove" else +pre_value

        if any(not i for i in [user_id, quartz_type, request, value]): 
            return await inter.send(
                translate("edit_member_not_full_info", inter.locale), 
                ephemeral=True, 
            )

        await self.bot.db.update_user_money(
            user_id=user_id, 
            type=quartz_type, 
            delta=value, 
        )
        await inter.send(
            translate("edit_member_quartz_complited", inter.locale), 
            ephemeral=True,
        )
        await inter.message.edit(
            components=edit_member_quartz_template(inter.author.id, inter.locale),
            flags=disnake.MessageFlags(is_components_v2=True)
        )
        del self.data[str(inter.message.id)]
        user = await self.bot.fetch_user(user_id)
        await user.send(
            translate(
                "edit_member_quartz_notify",
                inter.locale,
                quartz=f"{'+' if value > 0 else '-'}{value}{self.bot.conf.quartz_emojis[quartz_type]}"
            )
        )


def setup(bot: Bot) -> None:
    bot.add_cog(editMemberQuartzListener(bot))
