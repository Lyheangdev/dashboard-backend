from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from src.domain.utils.pagination_helper import calculateOffset
from src.infrastructure.models.process.process_model import ProcessModel


class ProcessRepositoy:
    def __init__(self, async_session: AsyncSession):
        self.session = async_session

    async def insert_one(self, model: ProcessModel):
        self.session.add(model)
        await self.session.flush()
        await self.session.refresh(model)
        return model

    async def find_all_without_pagination(self):
        stmt = select(ProcessModel).order_by(ProcessModel.created_at.desc())
        run_script = await self.session.execute(stmt)
        return run_script.scalars().all()

    async def find_all_with_pagination(self, page: int, page_size: int, offset: int):
        stmt = (
            select(ProcessModel)
            .options(joinedload(ProcessModel.creator))
            .order_by(ProcessModel.created_at.desc())
            .offset(calculateOffset(page=page, page_size=page_size))
            .limit(page_size)
        )
        run_script = await self.session.execute(stmt)
        return run_script.scalars().all()

    async def find_one_by_id(self, process_id: int) -> ProcessModel | None:
        stmt = (
            select(ProcessModel)
            .options(joinedload(ProcessModel.creator))
            .where(ProcessModel.id == process_id)
        )
        run_script = await self.session.execute(stmt)
        return run_script.scalar_one_or_none()

    async def find_one_by_name(self, name: str) -> ProcessModel | None:
        stmt = select(ProcessModel).where(ProcessModel.process == name)
        run_script = await self.session.execute(stmt)
        return run_script.scalar_one_or_none()

    async def find_some_by_ids(self, process_ids: list[int]):
        stmt = (
            select(ProcessModel)
            .order_by(ProcessModel.created_at.desc())
            .where(ProcessModel.id.in_(process_ids))
        )
        run_script = await self.session.execute(stmt)
        return run_script.scalars().all()

    async def delete_one_by_id(self, process_id: int):
        stmt = delete(ProcessModel).where(ProcessModel.id == process_id)
        await self.session.execute(stmt)
        await self.session.flush()

    async def delete_any_by_ids(self, process_ids: list[int]):
        stmt = delete(ProcessModel).where(ProcessModel.id.in_(process_ids))
        await self.session.execute(stmt)
        await self.session.flush()
