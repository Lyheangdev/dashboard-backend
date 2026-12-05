from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.utils.pagination_helper import calculateOffset
from src.infrastructure.models.process.process_model import ProcessModel


class ProcessRepositoy:
    def __init__(self, async_session: AsyncSession):
        self.session = async_session

    # @! Create process
    async def create_process(self, model: ProcessModel):
        self.session.add(model)
        await self.session.flush()
        await self.session.refresh(model)
        return model

    # @! Find all
    async def find_all(self):
        stmt = select(ProcessModel)
        run_script = await self.session.execute(stmt)
        return run_script.scalars().all()

    # @! Find all processes
    async def find_all_processes(self, page: int, page_size: int, offset: int):
        stmt = (
            select(ProcessModel)
            .offset(calculateOffset(page=page, page_size=page_size))
            .limit(page_size)
        )
        run_script = await self.session.execute(stmt)
        return run_script.scalars().all()

    # !@ Find process by id
    async def find_process_by_id(self, process_id: int) -> ProcessModel | None:
        stmt = select(ProcessModel).where(ProcessModel.id == process_id)
        run_script = await self.session.execute(stmt)
        return run_script.scalar_one_or_none()

    # !@ Find process by name
    async def find_process_by_name(self, name: str) -> ProcessModel | None:
        stmt = select(ProcessModel).where(ProcessModel.process == name)
        run_script = await self.session.execute(stmt)
        return run_script.scalar_one_or_none()

    # !@ Find anay processes by ids
    async def find_any_processes_by_ids(self, process_ids: list[int]):
        stmt = select(ProcessModel).where(ProcessModel.id.in_(process_ids))
        run_script = await self.session.execute(stmt)
        return run_script.scalars().all()

    # !@ Delete process by id
    async def delete_process_by_id(self, process_id: int):
        stmt = delete(ProcessModel).where(ProcessModel.id == process_id)
        await self.session.execute(stmt)
        await self.session.flush()

    # !@ Delete any processes by ids
    async def delete_any_processes_by_ids(self, process_ids: list[int]):
        stmt = delete(ProcessModel).where(ProcessModel.id.in_(process_ids))
        await self.session.execute(stmt)
        await self.session.flush()
