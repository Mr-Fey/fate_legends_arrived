from unbelievaboat import Client, HTTPError

from settings import conf

def normalize_value(value: float) -> float: 
    return round(max(value, 0.00), 2)


def get_money_draw(value: float, type: str) -> str: 
    return f"{value}{conf.quartz_emojis[conf.quartz_types.get(type, 'quartz')]}"


async def get_yen_balance(client: Client, guild_id: int, user_id: int) -> int:
    try:
        balance = await client.get_user_balance(guild_id, user_id)
    except HTTPError as error:
        if error.status != 404:
            raise
        return 0
    return balance.total