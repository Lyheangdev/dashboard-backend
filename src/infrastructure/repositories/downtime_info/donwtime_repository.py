from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from src.domain.utils.pagination_helper import calculateOffset
from src.infrastructure.models.downtime_info.downtime_info_model import DowntimeInfoModel


class DowntimeInfoRepositoy:
    def __init__(self, asyn_session: AsyncSession):
        self.session = asyn_session

    async def insert_one(self, model: DowntimeInfoModel):
        self.session.add(model)
        await self.session.flush()
        await self.session.refresh(model)
        return model

    async def find_all_without_pagination(self):
        stmt = select(DowntimeInfoModel).order_by(DowntimeInfoModel.created_at.desc())
        run_script = await self.session.execute(stmt)
        return run_script.scalars().all()

    async def find_all_with_pagination(self, page: int, page_size: int, offset: int):
        stmt = (
            select(DowntimeInfoModel)
            .options(joinedload(DowntimeInfoModel.creator))
            .order_by(DowntimeInfoModel.created_at.desc())
            .offset(calculateOffset(page=page, page_size=page_size))
            .limit(page_size)
        )
        run_script = await self.session.execute(stmt)
        return run_script.scalars().all()

    async def find_one_by_id(self, downtime_info_id: int) -> DowntimeInfoModel | None:
        stmt = (
            select(DowntimeInfoModel)
            .options(joinedload(DowntimeInfoModel.creator))
            .where(DowntimeInfoModel.id == downtime_info_id)
        )
        run_script = await self.session.execute(stmt)
        return run_script.scalar_one_or_none()

    async def find_one_by_code(self, code: str) -> DowntimeInfoModel | None:
        stmt = select(DowntimeInfoModel).where(DowntimeInfoModel.code == code)
        run_script = await self.session.execute(stmt)
        return run_script.scalar_one_or_none()

    async def find_some_by_ids(self, downtime_info_ids: list[int]):
        stmt = (
            select(DowntimeInfoModel)
            .where(DowntimeInfoModel.id.in_(downtime_info_ids))
            .order_by(DowntimeInfoModel.created_at.desc())
        )
        run_script = await self.session.execute(stmt)
        return run_script.scalars().all()

    async def delete_one_by_id(self, downtime_info_id: int):
        stmt = delete(DowntimeInfoModel).where(DowntimeInfoModel.id == downtime_info_id)
        await self.session.execute(stmt)
        await self.session.flush()

    async def delete_any_by_ids(self, downtime_info_ids: list[int]):
        stmt = delete(DowntimeInfoModel).where(DowntimeInfoModel.id.in_(downtime_info_ids))
        await self.session.execute(stmt)
        await self.session.flush()
