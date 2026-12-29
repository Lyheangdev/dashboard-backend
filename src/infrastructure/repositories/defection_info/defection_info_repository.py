from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from src.domain.utils.pagination_helper import calculateOffset
from src.infrastructure.models.defection_info.defection_info_model import DefectionInfoModel


class DefectionInfoRepositoy:
    def __init__(self, asyn_session: AsyncSession):
        self.session = asyn_session

    async def insert_one(self, model: DefectionInfoModel):
        self.session.add(model)
        await self.session.flush()
        await self.session.refresh(model)
        return model

    async def find_all_without_pagination(self):
        stmt = select(DefectionInfoModel).order_by(DefectionInfoModel.created_at.desc())
        run_script = await self.session.execute(stmt)
        return run_script.scalars().all()

    async def find_all_with_pagination(self, page: int, page_size: int, offset: int):
        stmt = (
            select(DefectionInfoModel)
            .options(joinedload(DefectionInfoModel.creator))
            .order_by(DefectionInfoModel.created_at.desc())
            .offset(calculateOffset(page=page, page_size=page_size))
            .limit(page_size)
        )
        run_script = await self.session.execute(stmt)
        return run_script.scalars().all()

    async def find_one_by_id(self, defection_info_id: int) -> DefectionInfoModel | None:
        stmt = (
            select(DefectionInfoModel)
            .options(joinedload(DefectionInfoModel.creator))
            .where(DefectionInfoModel.id == defection_info_id)
        )
        run_script = await self.session.execute(stmt)
        return run_script.scalar_one_or_none()

    async def find_one_by_one(self, mode: str) -> DefectionInfoModel | None:
        stmt = select(DefectionInfoModel).where(DefectionInfoModel.mode == mode)
        run_script = await self.session.execute(stmt)
        return run_script.scalar_one_or_none()

    async def find_some_by_ids(self, defection_info_ids: list[int]):
        stmt = (
            select(DefectionInfoModel)
            .where(DefectionInfoModel.id.in_(defection_info_ids))
            .order_by(DefectionInfoModel.created_at.desc())
        )
        run_script = await self.session.execute(stmt)
        return run_script.scalars().all()

    async def delete_one_by_id(self, defection_info_id: int):
        stmt = delete(DefectionInfoModel).where(DefectionInfoModel.id == defection_info_id)
        await self.session.execute(stmt)
        await self.session.flush()

    async def delete_any_by_ids(self, defection_info_ids: list[int]):
        stmt = delete(DefectionInfoModel).where(DefectionInfoModel.id.in_(defection_info_ids))
        await self.session.execute(stmt)
        await self.session.flush()
