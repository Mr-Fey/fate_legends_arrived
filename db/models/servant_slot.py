import sqlalchemy as sa 
from .base import BaseModel
from utils.enums import ServantRarity
from typing import Optional, TYPE_CHECKING

from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship,
)

if TYPE_CHECKING: 
    from .user import User 
    from .servant import Servant


class ServantSlot(BaseModel): 
    __table_args__ = (
        sa.UniqueConstraint("user_id", "index", name="uq_user_slot_index"),
    )

    id: Mapped[int] = mapped_column(
        sa.Integer(),
        primary_key=True,
        autoincrement=True,
    )
    index: Mapped[int] = mapped_column(sa.Integer(), nullable=False)  # номер слота
    image_url: Mapped[Optional[str]] = mapped_column(sa.Text(), nullable=True) #banner

    servant_id: Mapped[Optional[int]] = mapped_column(
        sa.ForeignKey("servants.id", ondelete="CASCADE"),
        nullable=True,
    )
    user_id: Mapped[int] = mapped_column(sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)

    user: Mapped["User"] = relationship(
        "User",
        back_populates="servants",
        lazy="selectin",
    )
    servant: Mapped["Servant"] = relationship(
        "Servant",
        lazy="joined",
    )

    @property
    def name(self) -> str: 
        return self.servant.name
    
    @property 
    def rarity(self) -> ServantRarity: 
        return self.servant.rarity 
    
    @property 
    def description(self) -> str: 
        return self.servant.description
    
    @property 
    def full_description(self) -> str: 
        return self.servant.full_description

    @property 
    def icon(self) -> str: 
        return self.servant.icon

    @property 
    def servant_rating(self) -> float: 
        return self.servant.servant_rating
        
    @property 
    def price(self) -> float: 
        return self.servant.price