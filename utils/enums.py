from enum import Enum
from typing import TYPE_CHECKING

from settings import conf


class ServantRarity(Enum):
    common = "common" 
    notcommon = "not-common"
    grand = "grand"
    rare = notcommon


class ItemRarity(Enum): 
    common = "common" 
    rare = "rare" 
    epic = "epic"
    legendary = "legendary"
    limited = "limited" 
    event = limited


if TYPE_CHECKING:
    class CharacterRace(Enum):
        undead = "undead"
        mage = "mage"
        civilian = "civilian"
        apostle = "apostle"
        servant = "servant"

    class CharacterClass(Enum):
        mage = "mage"
        apostle = "apostle"
        undead = "undead"
        civilian = "civilian"
        servant = "servant"

    class StandardRank(Enum):
        f = "f"
        e = "e"
        d = "d"
        c = "c"
        b_minus = "b_minus"
        b = "b"
        b_plus = "b_plus"
        a_minus = "a_minus"
        a = "a"
        a_plus = "a_plus"
        a_plus_plus = "a_plus_plus"
        s_minus = "s_minus"
        s = "s"
        s_plus = "s_plus"
        ex = "ex"

    ServantAgilityRank = StandardRank
else:
    CharacterRace = Enum(
        "CharacterRace",
        {name: race["value"] for name, race in conf.character_settings["races"].items()},
        module=__name__,
    )
    CharacterClass = Enum(
        "CharacterClass",
        {name.lower(): name for name in conf.character_settings["classes"]},
        module=__name__,
    )
    StandardRank = Enum(
        "StandardRank",
        {
            rank.lower().replace("-", "_minus").replace("+", "_plus"): rank
            for rank in conf.character_settings["ranks_standard"]
        },
        module=__name__,
    )
    ServantAgilityRank = StandardRank