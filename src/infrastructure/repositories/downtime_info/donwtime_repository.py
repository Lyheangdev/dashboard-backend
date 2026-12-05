from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.utils.pagination_helper import calculateOffset
from src.infrastructure.models.downtime_info.downtime_info_model import DowntimeInfoModel


class DowntimeInfoRepositoy:
    def __init__(self, asyn_session: AsyncSession):
        self.session = asyn_session

    # @! Create downtime_info
    async def create_downtime_info(self, model: DowntimeInfoModel):
        self.session.add(model)
        await self.session.flush()
        await self.session.refresh(model)
        return model

    # @! Find all downtime_infos
    async def find_all(self):
        stmt = select(DowntimeInfoModel)
        run_script = await self.session.execute(stmt)
        return run_script.scalars().all()

    # @! Find all downtime_infos
    async def find_all_downtime_infos(self, page: int, page_size: int, offset: int):
        stmt = (
            select(DowntimeInfoModel)
            .offset(calculateOffset(page=page, page_size=page_size))
            .limit(page_size)
        )
        run_script = await self.session.execute(stmt)
        return run_script.scalars().all()

    # !@ Find downtime_info by id
    async def find_downtime_info_by_id(self, downtime_info_id: int) -> DowntimeInfoModel | None:
        stmt = select(DowntimeInfoModel).where(DowntimeInfoModel.id == downtime_info_id)
        run_script = await self.session.execute(stmt)
        return run_script.scalar_one_or_none()

    # !@ Find downtime_info by name
    async def find_downtime_info_by_code(self, code: str) -> DowntimeInfoModel | None:
        stmt = select(DowntimeInfoModel).where(DowntimeInfoModel.code == code)
        run_script = await self.session.execute(stmt)
        return run_script.scalar_one_or_none()

    # !@ Find anay downtime_infoes by ids
    async def find_any_downtime_infos_by_ids(self, downtime_info_ids: list[int]):
        stmt = select(DowntimeInfoModel).where(DowntimeInfoModel.id.in_(downtime_info_ids))
        run_script = await self.session.execute(stmt)
        return run_script.scalars().all()

    # !@ Delete downtime_info by id
    async def delete_downtime_info_by_id(self, downtime_info_id: int):
        stmt = delete(DowntimeInfoModel).where(DowntimeInfoModel.id == downtime_info_id)
        await self.session.execute(stmt)
        await self.session.flush()

    # !@ Delete any downtime_infoes by ids
    async def delete_any_downtime_infoes_by_ids(self, downtime_info_ids: list[int]):
        stmt = delete(DowntimeInfoModel).where(DowntimeInfoModel.id.in_(downtime_info_ids))
        await self.session.execute(stmt)
        await self.session.flush()
