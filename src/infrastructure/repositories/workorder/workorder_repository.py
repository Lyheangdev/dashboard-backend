from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.infrastructure.models.workorder.workorder_model import WorkorderModel


class WorkOrderRepository:
    def __init__(self, async_session: AsyncSession):
        self.session = async_session

    # Create work order
    async def create_workorder(self, model: WorkorderModel) -> WorkorderModel:
        self.session.add(model)
        await self.session.flush()
        await self.session.refresh(model)
        return model

    # Find all work orders
    async def find_all(self) -> list[WorkorderModel]:
        stmt = select(WorkorderModel)
        run_script = await self.session.execute(stmt)
        return run_script.scalars().all()

    # Find all work orders
    async def find_all_workorders(self, page_size: int, offset: int) -> list[WorkorderModel]:
        return (
            await self.session.scalars(select(WorkorderModel).offset(offset).limit(page_size))
        ).all()

    # Find work order by ID
    async def find_workorder_by_id(self, workorder_id: int) -> WorkorderModel | None:
        return await self.session.scalar(
            select(WorkorderModel).where(WorkorderModel.id == workorder_id)
        )

    # Find work order by project id and code
    async def find_workorder_by_project_id_and_code(
        self, project_id: int, code: str
    ) -> WorkorderModel | None:
        return await self.session.scalar(
            select(WorkorderModel).where(
                WorkorderModel.project_id == project_id, WorkorderModel.code == code
            )
        )

    # Find work orders by IDs
    async def find_any_workorders_by_ids(self, workorder_ids: list[int]) -> list[WorkorderModel]:
        return (
            await self.session.scalars(
                select(WorkorderModel).where(WorkorderModel.id.in_(workorder_ids))
            )
        ).all()

    # Delete work order by ID
    async def delete_workorder_by_id(self, workorder_id: int) -> None:
        await self.session.execute(
            delete(WorkorderModel).where(WorkorderModel.id == workorder_id)
        )
        await self.session.flush()

    # Delete work orders by IDs
    async def delete_any_workorders_by_ids(self, workorder_ids: list[int]) -> None:
        await self.session.execute(
            delete(WorkorderModel).where(WorkorderModel.id.in_(workorder_ids))
        )
        await self.session.flush()
