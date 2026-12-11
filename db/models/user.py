import sqlalchemy as sa 
from .base import BaseModel
from typing import List, TYPE_CHECKING
from sqlalchemy.orm import Mapped, mapped_column, relationship


if TYPE_CHECKING: 
    from .servant_slot import ServantSlot
    from .inventory_slot import InventorySlot
    from .character import Character


class User(BaseModel):   
    id: Mapped[int] = mapped_column(
        sa.BigInteger(),
        primary_key=True,
        autoincrement=False,
    )

    profile_data: Mapped[dict] = mapped_column(sa.JSON(), default={}, nullable=False)

    quartz: Mapped[float] = mapped_column(sa.Float(), default=0, nullable=False)
    negative_quartz: Mapped[float] = mapped_column(sa.Float(), default=0, nullable=False)
    gold_quartz: Mapped[float] = mapped_column(sa.Float(), default=0, nullable=False)

    servants: Mapped[List["ServantSlot"]] = relationship(
        "ServantSlot",
        back_populates="user", 
        cascade="all, delete-orphan",
        lazy="selectin", 
    )
    inventory: Mapped[List["InventorySlot"]] = relationship(
        "InventorySlot", 
        back_populates="user", 
        cascade="all, delete-orphan",
        lazy="selectin",
    )
    characters: Mapped[List["Character"]] = relationship(
        "Character",
        back_populates="user",
        cascade="all, delete-orphan",
        lazy="selectin",
    )

    @property 
    def len_servant_slots(self) -> int:
        return len(self.servants)

    @property 
    def len_free_servants_slots(self) -> int:
        return len(self.free_servants_slots)

    @property 
    def len_servants(self) -> int:
        return len(self.servants_slots)

    @property 
    def servants_slots(self) -> List["ServantSlot"]:
        return [c for c in self.servants if c.servant_id]
    
    @property
    def free_servants_slots(self) -> List["ServantSlot"]:
        return [c for c in self.servants if not c.servant_id]
    
    @property
    def len_inventory_slots(self) -> int: 
        return len(self.inventory)
    
    @property 
    def len_free_inventory_slots(self) -> int: 
        return len([i for i in self.inventory if not i.item_id])

    @property 
    def len_inventory_items(self) -> int:
        return len(self.inventory_items) 
    
    @property 
    def inventory_items(self) -> List["InventorySlot"]: 
        return [i for i in self.inventory if i.item_id]
    
    @property 
    def free_inventory_slots(self) -> List["InventorySlot"]: 
        return [i for i in self.inventory if not i.item_id]
    
    @property
    def is_inkognito(self) -> bool: 
        return self.profile_data.get("inkognito", False)
    
    @property 
    def banner_id(self) -> int: 
        return self.profile_data.get("banner_id", 1)
