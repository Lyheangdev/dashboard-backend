from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from src.domain.utils.pagination_helper import calculateOffset
from src.infrastructure.models.location.location_model import LocationModel


class LocationRepositoy:
    def __init__(self, asyn_session: AsyncSession):
        self.session = asyn_session

    async def insert_one(self, model: LocationModel):
        self.session.add(model)
        await self.session.flush()
        await self.session.refresh(model)
        return model

    async def find_all_without_pagination(self):
        stmt = select(LocationModel)
        run_script = await self.session.execute(stmt)
        return run_script.scalars().all()

    async def find_all_with_pagination(self, page: int, page_size: int, offset: int):
        stmt = (
            select(LocationModel)
            .options(joinedload(LocationModel.creator))
            .offset(calculateOffset(page=page, page_size=page_size))
            .limit(page_size)
        )
        run_script = await self.session.execute(stmt)
        return run_script.scalars().all()

    async def find_one_by_id(self, location_id: int) -> LocationModel | None:
        stmt = (
            select(LocationModel)
            .options(joinedload(LocationModel.creator))
            .where(LocationModel.id == location_id)
        )
        run_script = await self.session.execute(stmt)
        return run_script.scalar_one_or_none()

    async def fine_one_by_name(self, name: str) -> LocationModel | None:
        stmt = select(LocationModel).where(LocationModel.location == name)
        run_script = await self.session.execute(stmt)
        return run_script.scalar_one_or_none()

    async def find_some_by_ids(self, location_ids: list[int]):
        stmt = select(LocationModel).where(LocationModel.id.in_(location_ids))
        run_script = await self.session.execute(stmt)
        return run_script.scalars().all()

    async def delete_one_by_id(self, location_id: int):
        stmt = delete(LocationModel).where(LocationModel.id == location_id)
        await self.session.execute(stmt)
        await self.session.flush()

    async def delete_any_by_ids(self, location_ids: list[int]):
        stmt = delete(LocationModel).where(LocationModel.id.in_(location_ids))
        await self.session.execute(stmt)
        await self.session.flush()
