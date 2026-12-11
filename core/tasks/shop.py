import logging

import disnake 
from disnake.ext import commands, tasks

from bot import Bot


_log = logging.getLogger(__name__)


class ShopTask(commands.Cog): 
    def __init__(self, bot: Bot) -> None: 
        self.bot = bot 
        self.messages = {}

    async def get_messageable_channel(
        self,
        channel_id: int,
    ) -> disnake.abc.Messageable | None:
        channel = self.bot.get_channel(channel_id)
        if channel is None:
            try:
                channel = await self.bot.fetch_channel(channel_id)
            except disnake.NotFound:
                _log.error(
                    "Shop channel %s was not found or is inaccessible to the bot",
                    channel_id,
                )
                return None
            except disnake.Forbidden:
                _log.exception("Access denied while fetching shop channel %s", channel_id)
                return None
            except disnake.HTTPException:
                _log.exception("Failed to fetch shop channel %s", channel_id)
                return None

        if not isinstance(channel, disnake.abc.Messageable):
            _log.error("Configured shop channel %s cannot receive messages", channel_id)
            return None
        return channel

    @commands.Cog.listener()
    async def on_ready(self):
        if not self.shop_task.is_running():
            self.shop_task.start()

    @tasks.loop(minutes=30)
    async def shop_task(self): 
        for channel_id, message_id in list(self.messages.items()):
            channel = await self.get_messageable_channel(channel_id)
            if channel is None:
                continue
            try:
                message = await channel.fetch_message(message_id)
                await message.delete()
            except disnake.NotFound:
                pass
            except disnake.Forbidden:
                _log.exception("Access denied deleting shop placeholder in channel %s", channel_id)
                continue
            except disnake.HTTPException:
                _log.exception("Failed to delete shop placeholder in channel %s", channel_id)
                continue
            self.messages.pop(channel_id, None)

        for channel_id in self.bot.conf.shop_channels_ids:
            channel = await self.get_messageable_channel(channel_id)
            if channel is None:
                continue
            try:
                message = await channel.send(
                    components=(),
                    flags=disnake.MessageFlags(is_components_v2=True),
                )
            except disnake.Forbidden:
                _log.exception("Access denied sending shop placeholder to channel %s", channel_id)
                continue
            except disnake.HTTPException:
                _log.exception("Failed to send shop placeholder to channel %s", channel_id)
                continue
            self.messages[channel_id] = message.id
         

def setup(bot: Bot): 
    bot.add_cog(ShopTask(bot))