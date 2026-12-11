from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.domain.utils.pagination_helper import calculateOffset
from src.infrastructure.models.line_process.line_process_model import LineProcessModel


class LineProcessRepository:
    def __init__(self, async_session: AsyncSession):
        self.session = async_session

    # Create line process
    async def create_line_process(self, model: LineProcessModel) -> LineProcessModel:
        self.session.add(model)
        await self.session.flush()
        await self.session.refresh(model)
        return model

    # Find line process by process id
    async def find_line_process_by_process_id(self, process_id: int):
        stmt = (
            select(LineProcessModel)
            .where(LineProcessModel.process_id == process_id)
            .options(
                selectinload(LineProcessModel.process),
                selectinload(LineProcessModel.line),
            )
        )
        run_script = await self.session.execute(stmt)
        return run_script.scalars().all()

    # Find all line processes
    async def find_all(self) -> list[LineProcessModel]:
        return (
            await self.session.scalars(
                select(LineProcessModel).options(
                    selectinload(LineProcessModel.process),
                    selectinload(LineProcessModel.line),
                )
            )
        ).all()

    # Find all line processes
    async def find_all_line_processes(
        self, page: int, page_size: int, offset: int
    ) -> list[LineProcessModel]:
        return (
            await self.session.scalars(
                select(LineProcessModel)
                .options(
                    selectinload(LineProcessModel.process), selectinload(LineProcessModel.line)
                )
                .offset(calculateOffset(page=page, page_size=page_size))
                .limit(page_size)
            )
        ).all()

    # Find line process by ID
    async def find_line_process_by_id(self, line_process_id: int) -> LineProcessModel | None:
        return await self.session.scalar(
            select(LineProcessModel)
            .where(LineProcessModel.id == line_process_id)
            .options(selectinload(LineProcessModel.process), selectinload(LineProcessModel.line))
        )

    # Find line process by name
    async def find_line_process_by_process_and_line(
        self, process_id: int, line_id: int
    ) -> LineProcessModel | None:
        return await self.session.scalar(
            select(LineProcessModel)
            .where(LineProcessModel.process_id == process_id, LineProcessModel.line_id == line_id)
            .options(selectinload(LineProcessModel.process), selectinload(LineProcessModel.line))
        )

    # Find line processes by IDs
    async def find_any_line_processes_by_ids(
        self, line_process_ids: list[int]
    ) -> list[LineProcessModel]:
        return (
            await self.session.scalars(
                select(LineProcessModel)
                .where(LineProcessModel.id.in_(line_process_ids))
                .options(
                    selectinload(LineProcessModel.process), selectinload(LineProcessModel.line)
                )
            )
        ).all()

    # Delete line process by ID
    async def delete_line_process_by_id(self, line_process_id: int) -> None:
        await self.session.execute(
            delete(LineProcessModel).where(LineProcessModel.id == line_process_id)
        )
        await self.session.flush()

    # Delete line processes by IDs
    async def delete_any_line_processes_by_ids(self, line_process_ids: list[int]) -> None:
        await self.session.execute(
            delete(LineProcessModel).where(LineProcessModel.id.in_(line_process_ids))
        )
        await self.session.flush()
