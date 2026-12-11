import random
import disnake
from bot import Bot
from disnake.ext import commands

from collections import defaultdict
from utils.templates import edit_member_servant_template 
from utils.localization import translate
from utils.injections import (
    Callback,
    custom_id_check, 
    callback_data_injection,
)


class editMemberServantListener(commands.Cog):
    def __init__(self, bot: Bot) -> None:
        self.bot = bot
        self.data = defaultdict(dict)

    @commands.Cog.listener(name="on_dropdown")
    @custom_id_check("edit_member_servant_user")
    @callback_data_injection()
    async def edit_member_servant_user(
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
        self.data[str(inter.message.id)]["user_id"] = inter.values[0] 

    @commands.Cog.listener(name="on_dropdown")
    @custom_id_check("edit_member_servant_id")
    @callback_data_injection()
    async def edit_member_servant_id(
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

        self.data[str(inter.message.id)]['servant_id'] = int(inter.values[0])

    @commands.Cog.listener(name="on_dropdown")
    @custom_id_check("edit_member_servant_slot_index")
    @callback_data_injection()
    async def edit_member_servant_slot_index(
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
        self.data[str(inter.message.id)]['slot_index'] = int(inter.values[0])


    @commands.Cog.listener(name="on_button_click")
    @custom_id_check("edit_member_servant_confirm")
    async def edit_member_servant_confirm(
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

        data = self.data[str(inter.message.id)]
        user_id = data.get('user_id')
        servant_id = data.get('servant_id')
        slot_index = data.get('slot_index')
        servant_name = translate("edit_member_servant_name", inter.locale)
        image_url = None

        pre_servants = await self.bot.db.get_all_servants()
        servants = {c.name: c.id for c in pre_servants}

        if any(i is None for i in [user_id, servant_id, slot_index]): 
            return await inter.send(
                translate("edit_member_not_full_info", inter.locale), 
                ephemeral=True, 
            )

        if servant_id != 0: 
            servant = await self.bot.db.get_servant_by_id(servant_id)
            servant_name = servant.name
            image_url = random.choice(servant.banners) if len(servant.banners) > 0 else servant.banners[0]

        await self.bot.db.update_user_servant_slot(
            user_id=user_id, 
            slot_index=slot_index, 
            servant_id=servant_id, 
            image_url=image_url, 
        )

        await inter.send(
            translate("edit_member_servant_complited", inter.locale), 
            ephemeral=True,
        )
        await inter.message.edit(
            components=edit_member_servant_template(inter.author.id, servants, inter.locale),
            flags=disnake.MessageFlags(is_components_v2=True)
        )

        del self.data[str(inter.message.id)]

        user = await self.bot.fetch_user(user_id)
        await user.send(
            translate(
                "edit_member_servant_notify",
                inter.locale,
                servant=servant_name, 
                slot_index=slot_index + 1,
            )
        )


def setup(bot: Bot) -> None: 
    bot.add_cog(editMemberServantListener(bot))