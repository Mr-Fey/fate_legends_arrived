from disnake import ButtonStyle, Locale, SelectOption, SeparatorSpacing, ui

from db.models import Character, ServantSlot
from settings import conf
from utils.character_progression import servant_recycling_experience
from utils.localization import translate
from ._general import back_to_profile_button

STAT_PAGE_SIZE = 8


def _localized_name(key: str, fallback: str, locale: Locale | str | None) -> str:
    translated = translate(key, locale)
    return fallback if translated == key else translated


def characters_menu_template(
    user_id: int,
    characters: list[Character],
    locale: Locale | str | None = None,
) -> ui.UIComponent:
    options = [
        SelectOption(
            label=character.name,
            value=str(character.index),
            description=translate(
                "character_select_description",
                locale,
                race=translate(f"character_race_{character.race.name}", locale),
                rank=character.rank.value,
            ),
        )
        for character in characters
    ]

    content = [
        back_to_profile_button(user_id),
        ui.Separator(),
        ui.TextDisplay(f"# {translate('character_menu_title', locale)}"),
    ]
    if options:
        content.append(
            ui.ActionRow(
                ui.StringSelect(
                    custom_id=f"character_open:{user_id}",
                    placeholder=translate("character_select_placeholder", locale),
                    options=options,
                )
            )
        )
    else:
        content.append(ui.TextDisplay(translate("character_empty", locale)))

    return [ui.Container(*content)]


def character_profile_template(
    character: Character,
    ability_page: int = 0,
    favorites_only: bool = False,
    locale: Locale | str | None = None,
    stats_page: int = 0,
    show_abilities: bool = False,
) -> ui.UIComponent:
    race = translate(f"character_race_{character.race.name}", locale)
    character_class = (
        translate(f"character_class_{character.character_class.name}", locale)
        if character.character_class
        else translate("character_not_set", locale)
    )

    rank = character.rank.value if hasattr(character.rank, "value") else str(character.rank)
    details = ui.TextDisplay(
        translate(
            "character_profile_details",
            locale,
            name=character.name,
            race=race,
            rank=rank,
            character_class=character_class,
            school=character.school or translate("character_not_set", locale),
            clan=character.clan or translate("character_not_set", locale),
        )
    )

    back_button = ui.Button(
        label=translate("character_back_button", locale),
        style=ButtonStyle.secondary,
        custom_id=f"character_menu:{character.user_id}",
    )
    if show_abilities:
        abilities = sorted(character.abilities, key=lambda ability: ability.id)
        if favorites_only:
            abilities = [ability for ability in abilities if ability.is_favorite]

        page_size = conf.character_settings["ability_page_size"]
        if not 1 <= page_size <= 4:
            raise ValueError("character_settings.ability_page_size must be between 1 and 4")
        pages = max(1, (len(abilities) + page_size - 1) // page_size)
        ability_page = max(0, min(ability_page, pages - 1))
        page_abilities = abilities[ability_page * page_size:(ability_page + 1) * page_size]

        abilities_body = [
            ui.TextDisplay(
                f"# {character.name}\n"
                f"## {translate('character_abilities_title', locale)}\n"
                f"-# {translate('character_page', locale, page=ability_page + 1, pages=pages)}"
            )
        ]
        for ability in page_abilities:
            ability_rank = ability.rank.value if hasattr(ability.rank, "value") else str(ability.rank)
            ability_text = (
                translate(
                    "character_ability_display",
                    locale,
                    ability=ability.name,
                    rank=ability_rank,
                    experience=ability.experience,
                    next_experience=ability.next_rank_experience,
                )
                if ability.next_rank_experience
                else translate(
                    "character_ability_maxed",
                    locale,
                    ability=ability.name,
                    rank=ability_rank,
                )
            )
            description = (ability.description or "").strip()
            if description:
                truncated_description = description[:100]
                if len(description) > 100:
                    truncated_description += "…"
                ability_text = f"{ability_text}\n-# {truncated_description}"

            abilities_body.extend([
                ui.Section(
                    ui.TextDisplay(ability_text),
                    accessory=ui.Button(
                        label=translate("character_upgrade_button", locale),
                        style=ButtonStyle.primary,
                        custom_id=(
                            f"character_upgrade_ability:{character.user_id}:"
                            f"{character.index}:{ability.id}"
                        ),
                    ),
                ),
                ui.ActionRow(
                    ui.Button(
                        label=translate(
                            "character_unfavorite_button"
                            if ability.is_favorite
                            else "character_favorite_button",
                            locale,
                        ),
                        style=(
                            ButtonStyle.success
                            if ability.is_favorite
                            else ButtonStyle.secondary
                        ),
                        custom_id=(
                            f"character_favorite:{character.user_id}:"
                            f"{character.index}:{ability.id}"
                        ),
                    ),
                ),
            ])

        if not page_abilities:
            abilities_body.append(
                ui.TextDisplay(translate("character_no_abilities", locale))
            )

        footer_buttons = [
            back_button,
            ui.Button(
                label=translate("character_stats_view_button", locale),
                style=ButtonStyle.secondary,
                custom_id=f"character_stats_page:{character.user_id}:{character.index}:0",
            ),
            ui.Button(
                label=translate(
                    "character_filter_all" if favorites_only else "character_filter_favorites",
                    locale,
                ),
                style=ButtonStyle.secondary,
                custom_id=(
                    f"character_filter:{character.user_id}:{character.index}:"
                    f"{0 if favorites_only else 1}"
                ),
            ),
            ui.Button(
                label="⬅",
                style=ButtonStyle.secondary,
                custom_id=(
                    f"character_abilities_page:{character.user_id}:"
                    f"{character.index}:{ability_page - 1}:{int(favorites_only)}"
                ),
                disabled=ability_page <= 0,
            ),
            ui.Button(
                label="⮕",
                style=ButtonStyle.secondary,
                custom_id=(
                    f"character_abilities_page:{character.user_id}:"
                    f"{character.index}:{ability_page + 1}:{int(favorites_only)}"
                ),
                disabled=ability_page >= pages - 1,
            ),
        ]
        return [
            ui.Container(*abilities_body),
            ui.Container(
                ui.Separator(spacing=SeparatorSpacing.large),
                ui.ActionRow(*footer_buttons),
            ),
        ]

    characteristics = sorted(character.characteristics.items())
    stats_pages = max(
        1,
        (len(characteristics) + STAT_PAGE_SIZE - 1) // STAT_PAGE_SIZE,
    )
    stats_page = max(0, min(stats_page, stats_pages - 1))
    page_characteristics = characteristics[
        stats_page * STAT_PAGE_SIZE:(stats_page + 1) * STAT_PAGE_SIZE
    ]
    stats_body = [
        details,
        ui.Separator(),
        ui.TextDisplay(
            f"## {translate('character_stats_title', locale)}\n"
            f"-# {translate('character_page', locale, page=stats_page + 1, pages=stats_pages)}"
        ),
    ]
    for name, data in page_characteristics:
        stat_name = _localized_name(f"character_stat_{name.lower()}", name, locale)
        description_key = data.get("description_key")
        if description_key:
            description = translate(description_key, locale)
        else:
            description = data.get("description", "")
        stat_rank = data.get("rank", conf.character_settings["ranks_standard"][0])
        next_experience = data.get(
            "next_rank_experience",
            conf.character_settings["default_next_rank_experience"],
        )
        if next_experience:
            stat_text = translate(
                "character_stat_display",
                locale,
                stat=stat_name,
                rank=stat_rank,
                bonus=data.get("rank_bonus", conf.character_settings["default_rank_bonus"]),
                experience=data.get("experience", conf.character_settings["default_experience"]),
                next_experience=next_experience,
            )
        else:
            stat_text = translate(
                "character_stat_maxed",
                locale,
                stat=stat_name,
                rank=stat_rank,
            )
        if description:
            stat_text = f"{stat_text}\n-# {description}"
        stats_body.append(
            ui.Section(
                ui.TextDisplay(stat_text),
                accessory=ui.Button(
                    label=translate("character_upgrade_button", locale),
                    style=ButtonStyle.primary,
                    custom_id=(
                        f"character_upgrade_characteristic:{character.user_id}:"
                        f"{character.index}:{name}"
                    ),
                ),
            )
        )

    return [
        ui.Container(*stats_body),
        ui.Container(
            ui.Separator(spacing=SeparatorSpacing.large),
            ui.ActionRow(
                back_button,
                ui.Button(
                    label=translate("character_abilities_view_button", locale),
                    style=ButtonStyle.secondary,
                    custom_id=f"character_abilities_view:{character.user_id}:{character.index}",
                ),
                ui.Button(
                    label="⬅",
                    style=ButtonStyle.secondary,
                    custom_id=(
                        f"character_stats_page:{character.user_id}:"
                        f"{character.index}:{stats_page - 1}"
                    ),
                    disabled=stats_page <= 0,
                ),
                ui.Button(
                    label="⮕",
                    style=ButtonStyle.secondary,
                    custom_id=(
                        f"character_stats_page:{character.user_id}:"
                        f"{character.index}:{stats_page + 1}"
                    ),
                    disabled=stats_page >= stats_pages - 1,
                ),
            ),
        ),
    ]


def character_upgrade_template(
    user_id: int,
    character_index: int,
    target_type: str,
    target_id: int | str,
    locale: Locale | str | None = None,
) -> ui.UIComponent:
    back_value = f"{character_index}:{target_type}:{target_id}"
    return [
        ui.Container(
            ui.ActionRow(
                ui.Button(
                    label=translate("character_back_button", locale),
                    style=ButtonStyle.secondary,
                    custom_id=f"character_profile:{user_id}:{character_index}",
                )
            ),
            ui.Separator(),
            ui.TextDisplay(f"# {translate('character_upgrade_source_title', locale)}"),
            ui.ActionRow(
                ui.Button(
                    label=translate("character_upgrade_item_unavailable", locale),
                    style=ButtonStyle.secondary,
                    disabled=True,
                ),
                ui.Button(
                    label=translate("character_upgrade_servant", locale),
                    style=ButtonStyle.primary,
                    custom_id=f"character_recycle_servant:{user_id}:{back_value}",
                ),
                ui.Button(
                    label=translate("character_upgrade_grail", locale),
                    style=ButtonStyle.success,
                    custom_id=f"character_use_grail:{user_id}:{back_value}",
                ),
            ),
        )
    ]


def character_recycle_servant_template(
    user_id: int,
    character_index: int,
    target_type: str,
    target_id: int | str,
    servant_slots: list[ServantSlot],
    locale: Locale | str | None = None,
) -> ui.UIComponent:
    options = [
        SelectOption(
            label=slot.servant.name,
            value=str(slot.index),
            description=translate(
                "character_recycle_servant_option_description",
                locale,
                experience=servant_recycling_experience(slot.servant.name),
            ),
        )
        for slot in servant_slots
        if slot.servant is not None
        and servant_recycling_experience(slot.servant.name) is not None
    ][:25]
    content = [
        ui.ActionRow(
            ui.Button(
                label=translate("character_back_button", locale),
                style=ButtonStyle.secondary,
                custom_id=f"character_profile:{user_id}:{character_index}",
            )
        ),
        ui.Separator(),
        ui.TextDisplay(f"# {translate('character_recycle_servant_title', locale)}"),
    ]
    if options:
        content.append(
            ui.ActionRow(
                ui.StringSelect(
                    custom_id=(
                        f"character_recycle_servant_select:{user_id}:"
                        f"{character_index}:{target_type}:{target_id}"
                    ),
                    placeholder=translate("character_recycle_servant_placeholder", locale),
                    options=options,
                )
            )
        )
    else:
        content.append(
            ui.TextDisplay(translate("character_recycle_servant_empty", locale))
        )

    return [ui.Container(*content)]
