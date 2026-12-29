from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from src.infrastructure.models.workorder.workorder_model import WorkorderModel


class WorkOrderRepository:
    def __init__(self, async_session: AsyncSession):
        self.session = async_session

    async def insert_one(self, model: WorkorderModel) -> WorkorderModel:
        self.session.add(model)
        await self.session.flush()
        await self.session.refresh(model)
        return model

    async def find_all_without_pagination(self) -> list[WorkorderModel]:
        stmt = select(WorkorderModel)
        run_script = await self.session.execute(stmt)
        return run_script.scalars().all()

    async def find_all_with_pagination(self, page_size: int, offset: int) -> list[WorkorderModel]:
        stmt = (
            select(WorkorderModel)
            .options(joinedload(WorkorderModel.creator))
            .offset(offset)
            .limit(page_size)
        )
        run_script = await self.session.execute(stmt)
        return run_script.scalars().all()

    async def find_one_by_id(self, workorder_id: int) -> WorkorderModel | None:
        stmt = (
            select(WorkorderModel)
            .options(joinedload(WorkorderModel.creator))
            .where(WorkorderModel.id == workorder_id)
        )
        run_script = await self.session.execute(stmt)
        return run_script.scalar_one_or_none()

    async def find_one_by_params(self, project_id: int, code: str) -> WorkorderModel | None:
        stmt = select(WorkorderModel).where(
            WorkorderModel.project_id == project_id, WorkorderModel.code == code
        )
        run_script = await self.session.execute(stmt)
        return run_script.scalar_one_or_none()

    async def find_some_by_ids(self, workorder_ids: list[int]) -> list[WorkorderModel]:
        stmt = select(WorkorderModel).where(WorkorderModel.id.in_(workorder_ids))
        run_script = await self.session.execute(stmt)
        return run_script.scalars().all()

    async def delete_one_by_id(self, workorder_id: int) -> None:
        stmt = delete(WorkorderModel).where(WorkorderModel.id == workorder_id)
        await self.session.execute(stmt)
        await self.session.flush()

    async def delete_any_by_ids(self, workorder_ids: list[int]) -> None:
        stmt = delete(WorkorderModel).where(WorkorderModel.id.in_(workorder_ids))
        await self.session.execute(stmt)
        await self.session.flush()
