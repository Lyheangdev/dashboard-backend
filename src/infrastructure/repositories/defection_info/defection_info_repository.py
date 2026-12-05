from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.utils.pagination_helper import calculateOffset
from src.infrastructure.models.defection_info.defection_info_model import DefectionInfoModel


class DefectionInfoRepositoy:
    def __init__(self, asyn_session: AsyncSession):
        self.session = asyn_session

    # @! Create defection_info
    async def create_defection_info(self, model: DefectionInfoModel):
        self.session.add(model)
        await self.session.flush()
        await self.session.refresh(model)
        return model

    # @! Find all defection_infos
    async def find_all(self):
        stmt = select(DefectionInfoModel)
        run_script = await self.session.execute(stmt)
        return run_script.scalars().all()

    # @! Find all defection_infos
    async def find_all_defection_infos(self, page: int, page_size: int, offset: int):
        stmt = (
            select(DefectionInfoModel)
            .offset(calculateOffset(page=page, page_size=page_size))
            .limit(page_size)
        )
        run_script = await self.session.execute(stmt)
        return run_script.scalars().all()

    # !@ Find defection_info by id
    async def find_defection_info_by_id(
        self, defection_info_id: int
    ) -> DefectionInfoModel | None:
        stmt = select(DefectionInfoModel).where(DefectionInfoModel.id == defection_info_id)
        run_script = await self.session.execute(stmt)
        return run_script.scalar_one_or_none()

    # !@ Find defection_info by name
    async def find_defection_info_by_mode(self, mode: str) -> DefectionInfoModel | None:
        stmt = select(DefectionInfoModel).where(DefectionInfoModel.mode == mode)
        run_script = await self.session.execute(stmt)
        return run_script.scalar_one_or_none()

    # !@ Find anay defection_infoes by ids
    async def find_any_defection_infos_by_ids(self, defection_info_ids: list[int]):
        stmt = select(DefectionInfoModel).where(DefectionInfoModel.id.in_(defection_info_ids))
        run_script = await self.session.execute(stmt)
        return run_script.scalars().all()

    # !@ Delete defection_info by id
    async def delete_defection_info_by_id(self, defection_info_id: int):
        stmt = delete(DefectionInfoModel).where(DefectionInfoModel.id == defection_info_id)
        await self.session.execute(stmt)
        await self.session.flush()

    # !@ Delete any defection_infoes by ids
    async def delete_any_defection_infoes_by_ids(self, defection_info_ids: list[int]):
        stmt = delete(DefectionInfoModel).where(DefectionInfoModel.id.in_(defection_info_ids))
        await self.session.execute(stmt)
        await self.session.flush()
