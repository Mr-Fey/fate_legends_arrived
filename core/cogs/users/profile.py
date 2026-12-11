import disnake
from bot import Bot

from disnake.ext import commands
from disnake.i18n import Localised

from utils.imgen import servants_image_generate
from utils.economy import get_yen_balance
from utils.localization import translate
from utils.templates import profile_template


class ProfileCog(commands.Cog):
    def __init__(self, bot: Bot) -> None:
        self.bot = bot

    @commands.slash_command(
        name="profile",
        description=Localised("View your profile", key="profile_command_description"),
    )
    async def profile(
        self,
        inter: disnake.AppCmdInter,
        member: disnake.Member = commands.Param(
            default=lambda inter: inter.author,
            description=Localised("View member's profile", key="profile_member_description"),
        ),
    ):
        if member.bot:
            return await inter.response.send_message(
                translate("bots_not_allowed_error", inter.locale),
                ephemeral=True,
            )

        profile_user = await self.bot.db.create_or_get_user(id=member.id, quartz=1)
        is_author = inter.author.id == member.id

        await inter.response.defer(ephemeral=profile_user.is_inkognito)

        if profile_user.is_inkognito and not is_author:
            return await inter.send(
                translate("profile_inkognito_error", inter.locale),
                ephemeral=True,
            )

        banner = await servants_image_generate(profile_user.servants, profile_user.banner_id)
        yens = await get_yen_balance(
            self.bot.client,
            inter.guild_id,
            profile_user.id,
        )

        await inter.send(
            file=banner, 
            components=profile_template(is_author, profile_user, yens, inter.locale),
            flags=disnake.MessageFlags(is_components_v2=True, ephemeral=profile_user.is_inkognito),
        )


def setup(bot: Bot) -> None:
    bot.add_cog(ProfileCog(bot))