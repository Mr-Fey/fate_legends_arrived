from dataclasses import dataclass
from db.models import Servant


@dataclass
class Callback: 
    custom_id: str 
    author_id: int | None
    value_id: int | None


@dataclass
class Result: 
    type: str 
    description: str
    servant: Servant | None = None