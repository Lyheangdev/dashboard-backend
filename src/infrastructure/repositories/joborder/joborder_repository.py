from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.infrastructure.models.joborder.joborder_model import JoborderModel


class JobOrderRepository:
    def __init__(self, async_session: AsyncSession):
        self.session = async_session

    # Create job order
    async def create_joborder(self, model: JoborderModel) -> JoborderModel:
        self.session.add(model)
        await self.session.flush()
        await self.session.refresh(model)
        return model

    # Find all job orders
    async def find_all(self) -> list[JoborderModel]:
        return (await self.session.scalars(select(JoborderModel))).all()

    # Find all job orders
    async def find_all_joborders(self, page_size: int, offset: int) -> list[JoborderModel]:
        stmt = (
            select(JoborderModel)
            .options(selectinload(JoborderModel.workorder))
            .offset(offset)
            .limit(page_size)
        )
        run_script = await self.session.execute(stmt)
        return run_script.scalars().all()

    # Find job order by ID
    async def find_joborder_by_id(self, joborder_id: int) -> JoborderModel | None:
        return await self.session.scalar(
            select(JoborderModel)
            .options(selectinload(JoborderModel.workorder))
            .where(JoborderModel.id == joborder_id)
        )

    # Find job order by workorder ID and code
    async def find_joborder_by_workorder_id(self, workorder_id: int) -> JoborderModel | None:
        return await self.session.scalar(
            select(JoborderModel).where(
                JoborderModel.workorder_id == workorder_id,
            )
        )

    # Find job order by workorder ID and code
    async def find_joborder_by_workorder_id_and_qty(
        self, workorder_id: int, qty: str
    ) -> JoborderModel | None:
        return await self.session.scalar(
            select(JoborderModel).where(
                JoborderModel.workorder_id == workorder_id,
                JoborderModel.qty == qty,
            )
        )

    # Find job orders by IDs
    async def find_any_joborders_by_ids(self, joborder_ids: list[int]) -> list[JoborderModel]:
        return (
            await self.session.scalars(
                select(JoborderModel).where(JoborderModel.id.in_(joborder_ids))
            )
        ).all()

    # Delete job order by ID
    async def delete_joborder_by_id(self, joborder_id: int) -> None:
        await self.session.execute(delete(JoborderModel).where(JoborderModel.id == joborder_id))
        await self.session.flush()

    # Delete job orders by IDs
    async def delete_any_joborders_by_ids(self, joborder_ids: list[int]) -> None:
        await self.session.execute(
            delete(JoborderModel).where(JoborderModel.id.in_(joborder_ids))
        )
        await self.session.flush()
