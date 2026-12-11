from disnake import ButtonStyle, Color, MediaGalleryItem, ui, Locale

from db.models import Servant, User
from utils.localization import translate
from utils.types import Result

from ._general import back_to_profile_button, servant_info_select, quote


def servant_control_template(
    user: User,
    locale: Locale | str | None = None,
) -> ui.UIComponent:
    return [
        ui.Container(
            back_to_profile_button(user.id),
            ui.Separator(),
            ui.TextDisplay(
                translate("profile_template_title", locale, user=f"<@{user.id}>")
            ),
            ui.Separator(),
            ui.MediaGallery(
                MediaGalleryItem(
                    media="attachment://servants_banner.png",
                )
            ),
            *([servant_info_select(user)]) if user.len_servants else (),
            ui.ActionRow(
                ui.Button(
                    label=translate("servants_summon_button", locale),
                    style=ButtonStyle.primary,
                    custom_id=f"summon_servant:{user.id}",
                ),
                ui.Button(
                    label=translate("servants_disperse_button", locale),
                    style=ButtonStyle.danger,
                    custom_id=f"sell_servant_menu:{user.id}",
                    disabled=True,
                ),
                ui.Button(
                    label=translate("servants_upgrade_button", locale),
                    style=ButtonStyle.secondary,
                    custom_id=f"upgrade_servant_menu:{user.id}",
                    disabled=True,
                ),
            ),
        )
    ]


def servant_info_template(servant: Servant) -> ui.UIComponent:
    return [
        ui.Container(
            ui.Section(
                ui.TextDisplay(f"# {servant.name} {servant.servant_rating}♦CR"),
                accessory=ui.Thumbnail(servant.icon or "https://upload.wikimedia.org/wikipedia/commons/thumb/5/55/Question_Mark.svg/960px-Question_Mark.svg.png?utm_source=en.wikipedia.org&utm_campaign=index&utm_content=thumbnail")
            ),
            ui.Separator(),
            ui.TextDisplay(servant.full_description),
            ui.Separator(),
            ui.MediaGallery(
                *(
                    MediaGalleryItem(
                        media=img,
                    )
                    for img in servant.banners
                )
            ),
            accent_colour=Color(int(servant.rarity_color, 16)),
        )
    ]


def summon_servant_menu_template(
    user: User,
    locale: Locale | str | None = None,
) -> ui.UIComponent:
    return [
        ui.Container(
            back_to_profile_button(user.id),
            ui.MediaGallery(
                MediaGalleryItem(
                    media="https://static2.klipy.com/ii/4e7bea9f7a3371424e6c16ebc93252fe/82/1e/1qvSh3ZiyEmMZU7GX99r.gif"
                ),
            ),
            ui.TextDisplay(f"### - {quote()}"),
            ui.ActionRow(
                ui.Button(
                    label=translate("summon_common_button", locale, amount=user.quartz),
                    custom_id=f"common_summon:{user.id}",
                    style=ButtonStyle.secondary,
                ),
                ui.Button(
                    label=translate("summon_rare_button", locale, amount=user.negative_quartz),
                    custom_id=f"negative_summon:{user.id}",
                    style=ButtonStyle.secondary,
                ),
                ui.Button(
                    label=translate("summon_legendary_button", locale, amount=user.gold_quartz),
                    custom_id=f"gold_summon:{user.id}",
                    style=ButtonStyle.secondary,
                ),
            ),
        )
    ]


def summon_servant_template(
    user: User,
    locale: Locale | str | None = None,
) -> ui.UIComponent:
    return [
        ui.Container(
            ui.MediaGallery(
                MediaGalleryItem(
                    media="https://64.media.tumblr.com/681134f362163899943e23f777ee25dd/4c2815bb07a2ccb7-87/s540x810/1001e0145cead8d4ceaa9f55fcf5792b0953f476.gif"
                ),
            ),
            ui.TextDisplay(f"### - {quote()}"),
            ui.ActionRow(
                ui.Button(
                    label=translate("summon_common_button", locale, amount=user.quartz),
                    custom_id=f"common_summon:{user.id}",
                    style=ButtonStyle.secondary,
                    disabled=True,
                ),
                ui.Button(
                    label=translate("summon_rare_button", locale, amount=user.negative_quartz),
                    custom_id=f"negative_summon:{user.id}",
                    style=ButtonStyle.secondary,
                    disabled=True,
                ),
                ui.Button(
                    label=translate("summon_legendary_button", locale, amount=user.gold_quartz),
                    custom_id=f"gold_summon:{user.id}",
                    style=ButtonStyle.secondary,
                    disabled=True,
                ),
            ),
        )
    ]


def summon_servant_result_template(
    author_id: int,
    result: Result,
    description: str = None, 
    locale: Locale | str | None = None,
) -> ui.UIComponent:
    if result.type == "servant":
        servant = result.servant
        description = servant.description
        image = servant.icon
    elif result.type == "money":
        image = "https://i0.wp.com/media4.giphy.com/media/b96PWARO1Z5YY/giphy.gif"
    elif result.type == "quartz":
        image = "https://tenor.com/bBtdG.gif"
    elif result.type == "nothing":
        image = "https://media.tenor.com/x8v1oNUOmg4AAAAM/rickroll-roll.gif"

    return [
        ui.Container(
            ui.Section(
                ui.TextDisplay(description or result.description), 
                accessory=ui.Thumbnail(image)
            ),

            *(
                [
                    ui.ActionRow(
                        ui.Button(
                            label=translate("summon_accept_button", locale),
                            style=ButtonStyle.green, 
                            custom_id=f"save_servant:{author_id}:{servant.id}", 
                        ), 
                        ui.Button(
                            label=translate("summon_disperse_button", locale, price=servant.price),
                            style=ButtonStyle.danger, 
                            custom_id=f"sell_servant:{author_id}:{servant.id}", 
                        )
                    ) 
                ] if result.type == "servant" else []
            ), 

            ui.ActionRow(
                ui.Button(
                    label=translate("summon_retry_button", locale),
                    style=ButtonStyle.secondary, 
                    custom_id=f"summon_servant:{author_id}"
                )
            )
        )
    ]


def summon_servant_final_template(
    author_id: int,
    servant: Servant,
    is_saved: bool = True,
    locale: Locale | str | None = None,
) -> ui.UIComponent:
    text = translate(
        "summon_saved_status" if is_saved else "summon_dispersed_status",
        locale,
    )
    return [
        ui.Container(
            ui.Section(
                ui.TextDisplay(f"## {servant.name} {text}"),
                accessory=ui.Thumbnail(servant.icon)
            ),
            ui.ActionRow(
                ui.Button(
                    label=translate("summon_retry_button", locale),
                    style=ButtonStyle.secondary, 
                    custom_id=f"summon_servant:{author_id}"
                )
            )
        )
    ]
