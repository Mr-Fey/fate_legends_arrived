from disnake import (
    ui,
    Locale,
    ButtonStyle,
    SelectOption,
    MediaGalleryItem,
)

from utils.localization import translate


def edit_member_servant_template(
    author_id: int,
    servants: dict[str, int],
    locale: Locale | str | None = None,
) -> ui.UIComponent:
    return [
        ui.Container(
            ui.TextDisplay("Выберите пользователя:"),
            ui.ActionRow(
                ui.UserSelect(
                    custom_id=f"edit_member_servant_user:{author_id}",
                    min_values=1,
                    max_values=1,
                )
            ),
            ui.Separator(),
            ui.TextDisplay("Выберите Персонажа:"),
            ui.ActionRow(
                ui.StringSelect(
                    custom_id=f"edit_member_servant_id:{author_id}",
                    options=[
                        SelectOption(label="Убрать", value="0"),
                        *(
                            SelectOption(label=name, value=str(id))
                            for name, id in servants.items()
                        )
                    ],   
                    min_values=1,
                    max_values=1,
                )
            ),
            ui.Separator(),
            ui.TextDisplay("Выберите слот:"),
            ui.ActionRow(
                ui.StringSelect(
                    custom_id=f"edit_member_servant_slot_index:{author_id}",
                    options=[
                        SelectOption(label="1", value="0", description="Пьерви й"),
                        SelectOption(label="2", value="1", description="Втарой"),
                        SelectOption(label="3", value="2", description="Третмй"),
                    ],
                    max_values=1,
                    min_values=1,
                )
            ),
            ui.Separator(),
            ui.ActionRow(
                ui.Button(
                    label=translate("confirm_button", locale),
                    custom_id=f"edit_member_servant_confirm:{author_id}",
                    style=ButtonStyle.primary, 
                )
            )
        )
    ]


def edit_member_quartz_template(
    author_id: int,
    locale: Locale | str | None = None,
) -> ui.UIComponent:
    return [
        ui.Container(
            ui.TextDisplay("Выберите пользователя:"),
            ui.ActionRow(
                ui.UserSelect(
                    custom_id=f"edit_member_quartz_user:{author_id}",
                    min_values=1,
                    max_values=1,
                )
            ),
            ui.Separator(),
            ui.TextDisplay("Выберите тип кварца:"),
            ui.ActionRow(
                ui.StringSelect(
                    custom_id=f"edit_member_quartz_type:{author_id}",
                    options=[
                        SelectOption(label="Обычный", value="quartz"),
                        SelectOption(label="Негатив", value="negative_quartz"), 
                        SelectOption(label="Золотой", value="gold_quartz"), 
                    ],
                    min_values=1,
                    max_values=1,
                )
            ),
            ui.Separator(),
            ui.TextDisplay("Выберите количество:"),
            ui.ActionRow(
                ui.StringSelect(
                    custom_id=f"edit_member_quartz_value:{author_id}",
                    options=[
                        SelectOption(label="1", value="1", description="Адин"),
                        SelectOption(label="5", value="5", description="Пят"),
                        SelectOption(label="10", value="10", description="Десат"),
                    ],
                    max_values=1,
                    min_values=1,
                )
            ),
            ui.Separator(),
            ui.TextDisplay("Выберите задачу:"),
            ui.ActionRow(
                ui.StringSelect(
                    custom_id=f"edit_member_quartz_request:{author_id}", 
                    options=[
                        SelectOption(label="Добавить", value="add"), 
                        SelectOption(label="Отнять", value="remove"), 
                    ]
                )
            ),
            ui.Separator(),
            ui.ActionRow(
                ui.Button(
                    label=translate("confirm_button", locale),
                    custom_id=f"edit_member_quartz_confirm:{author_id}", 
                    style=ButtonStyle.primary, 
                )
            )
        )
    ]