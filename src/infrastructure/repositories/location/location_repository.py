from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.utils.pagination_helper import calculateOffset
from src.infrastructure.models.location.location_model import LocationModel


class LocationRepositoy:
    def __init__(self, asyn_session: AsyncSession):
        self.session = asyn_session

    # @! Create location
    async def create_location(self, model: LocationModel):
        self.session.add(model)
        await self.session.flush()
        await self.session.refresh(model)
        return model

    # @! Find all locations
    async def find_all(self):
        stmt = select(LocationModel)
        run_script = await self.session.execute(stmt)
        return run_script.scalars().all()

    # @! Find all locations
    async def find_all_locations(self, page: int, page_size: int, offset: int):
        stmt = (
            select(LocationModel)
            .offset(calculateOffset(page=page, page_size=page_size))
            .limit(page_size)
        )
        run_script = await self.session.execute(stmt)
        return run_script.scalars().all()

    # !@ Find location by id
    async def find_location_by_id(self, location_id: int) -> LocationModel | None:
        stmt = select(LocationModel).where(LocationModel.id == location_id)
        run_script = await self.session.execute(stmt)
        return run_script.scalar_one_or_none()

    # !@ Find location by name
    async def find_location_by_name(self, name: str) -> LocationModel | None:
        stmt = select(LocationModel).where(LocationModel.location == name)
        run_script = await self.session.execute(stmt)
        return run_script.scalar_one_or_none()

    # !@ Find anay locations by ids
    async def find_any_locations_by_ids(self, location_ids: list[int]):
        stmt = select(LocationModel).where(LocationModel.id.in_(location_ids))
        run_script = await self.session.execute(stmt)
        return run_script.scalars().all()

    # !@ Delete location by id
    async def delete_location_by_id(self, location_id: int):
        stmt = delete(LocationModel).where(LocationModel.id == location_id)
        await self.session.execute(stmt)
        await self.session.flush()

    # !@ Delete any locations by ids
    async def delete_any_locations_by_ids(self, location_ids: list[int]):
        stmt = delete(LocationModel).where(LocationModel.id.in_(location_ids))
        await self.session.execute(stmt)
        await self.session.flush()
