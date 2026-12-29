from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.infrastructure.models.joborder.joborder_model import JoborderModel


class JobOrderRepository:
    def __init__(self, async_session: AsyncSession):
        self.session = async_session

    async def insert_one(self, model: JoborderModel) -> JoborderModel:
        self.session.add(model)
        await self.session.flush()
        await self.session.refresh(model)
        return model

    async def find_all_without_pagination(self) -> list[JoborderModel]:
        stmt = select(JoborderModel).order_by(JoborderModel.created_at.desc())
        run_script = await self.session.execute(stmt)
        return run_script.scalars().all()

    async def find_all_with_pagination(self, page_size: int, offset: int) -> list[JoborderModel]:
        stmt = (
            select(JoborderModel)
            .options(selectinload(JoborderModel.workorder), selectinload(JoborderModel.creator))
            .order_by(JoborderModel.created_at.desc())
            .offset(offset)
            .limit(page_size)
        )
        run_script = await self.session.execute(stmt)
        return run_script.scalars().all()

    async def find_one_by_id(self, joborder_id: int) -> JoborderModel | None:
        stmt = (
            select(JoborderModel)
            .options(selectinload(JoborderModel.workorder), selectinload(JoborderModel.creator))
            .where(JoborderModel.id == joborder_id)
        )
        run_script = await self.session.execute(stmt)
        return run_script.scalar_one_or_none()

    async def find_one_by_workorder_id(self, workorder_id: int) -> JoborderModel | None:
        stmt = select(JoborderModel).where(
            JoborderModel.workorder_id == workorder_id,
        )
        run_script = await self.session.execute(stmt)
        return run_script.scalar_one_or_none()

    async def find_one_by_params(self, workorder_id: int, qty: str) -> JoborderModel | None:
        stmt = select(JoborderModel).where(
            JoborderModel.workorder_id == workorder_id,
            JoborderModel.qty == qty,
        )
        run_script = await self.session.execute(stmt)
        return run_script.scalar_one_or_none()

    async def find_some_by_ids(self, joborder_ids: list[int]) -> list[JoborderModel]:
        stmt = (
            select(JoborderModel)
            .where(JoborderModel.id.in_(joborder_ids))
            .order_by(JoborderModel.created_at.desc())
        )
        run_script = await self.session.execute(stmt)
        return run_script.scalars().all()

    async def delete_one_by_id(self, joborder_id: int) -> None:
        stmt = delete(JoborderModel).where(JoborderModel.id == joborder_id)
        await self.session.execute(stmt)
        await self.session.flush()

    async def delete_any_by_ids(self, joborder_ids: list[int]) -> None:
        stmt = delete(JoborderModel).where(JoborderModel.id.in_(joborder_ids))
        await self.session.execute(stmt)
        await self.session.flush()
