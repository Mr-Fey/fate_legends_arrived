import sqlalchemy as sa
from typing import AsyncContextManager
from sqlalchemy.ext.asyncio import AsyncSession

from db.models import Servant
from utils.enums import ServantRarity


class ServantRepo:
    def session(self) -> AsyncContextManager[AsyncSession]:
        ...

    async def create_servant(self, **kwargs) -> None: 
        async with self.session() as session: 
            servant = Servant(**kwargs)
            session.add(servant) 
            await session.flush()
            await session.commit()

    async def get_all_servants(
        self,
        rarity: ServantRarity | None = None,
    ) -> list[Servant]:
        stmt = sa.select(Servant)
        if rarity is not None:
            stmt = stmt.where(Servant.rarity == rarity)
        async with self.session() as session:
            result = await session.execute(stmt)
            return list(result.scalars().all())

    async def get_servant_by_name(self, name: str) -> Servant | None:
        stmt = sa.select(Servant).where(sa.func.lower(Servant.name) == name.lower())

        async with self.session() as session:
            result = await session.execute(stmt)
            return result.scalar_one_or_none()


    async def get_servant_by_id(self, id: int) -> Servant | None:
        stmt = sa.select(Servant).where(Servant.id == id)

        async with self.session() as session:
            result = await session.execute(stmt)
            return result.scalar_one_or_none()
    
