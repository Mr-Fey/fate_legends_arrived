import disnake 
import logging
from typing import List
from db.models import User, Servant


_log = logging.getLogger(__name__)


def member_servants(
    inter: disnake.AppCmdInter, 
    input: str, 
    user: User, 
) -> list: 
    try:
        return [
            c.name
            for c in user.servants_slots
            if c.name
            and input.casefold() in c.name.casefold()
        ]
    except Exception as e:
        _log.error(f"Member Servants Autocomplete error: {e}")
        return []


def servants(
    inter: disnake.AppCmdInter, 
    input: str, 
    servants: List[Servant],
) -> list: 
    try: 
        return [
            c.name 
            for c in servants
            if input.casefold() in c.name.casefold()
        ]
    except Exception as e:
        _log.error(f"Servants Autocomplete error: {e}")
        return []