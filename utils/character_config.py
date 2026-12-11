from typing import Any

from settings import conf
from utils.enums import CharacterClass, CharacterRace


def get_character_class_for_race(race: CharacterRace) -> CharacterClass:
    for class_name, settings in conf.character_settings["classes"].items():
        if settings["race"] == race.value:
            return CharacterClass(class_name)
    raise ValueError(f"No character class is configured for race {race.value!r}")


def get_character_class_settings(character_class: CharacterClass) -> dict[str, Any]:
    try:
        return conf.character_settings["classes"][character_class.value]
    except KeyError as error:
        raise ValueError(
            f"No character settings are configured for {character_class.value!r}"
        ) from error


def build_characteristics(race: CharacterRace) -> dict[str, dict[str, Any]]:
    character_class = get_character_class_for_race(race)
    class_settings = get_character_class_settings(character_class)
    default_rank = conf.character_settings["ranks_standard"][0]
    next_rank_experience = conf.character_settings["rank_experience_thresholds"][
        default_rank
    ]

    return {
        stat["name"]: {
            "rank": default_rank,
            "rank_bonus": 0,
            "experience": 0,
            "next_rank_experience": next_rank_experience,
            "description_key": stat["description_key"],
        }
        for stat in class_settings["stats"]
    }
