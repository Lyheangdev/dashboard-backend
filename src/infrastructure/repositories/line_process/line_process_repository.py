from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.domain.utils.pagination_helper import calculateOffset
from src.infrastructure.models.line_process.line_process_model import LineProcessModel
from src.infrastructure.models.process.process_model import ProcessModel


class LineProcessRepository:
    def __init__(self, async_session: AsyncSession):
        self.session = async_session

    async def insert_one(self, model: LineProcessModel) -> LineProcessModel:
        self.session.add(model)
        await self.session.flush()
        await self.session.refresh(model)
        return model

    async def find_all_without_pagination(self) -> list[LineProcessModel]:
        stmt = (
            select(LineProcessModel)
            .options(
                selectinload(LineProcessModel.process),
                selectinload(LineProcessModel.line),
            )
            .order_by(LineProcessModel.created_at.desc())
        )
        run_script = await self.session.execute(stmt)
        return run_script.scalars().all()

    async def find_all_with_pagination(
        self, page: int, page_size: int, offset: int
    ) -> list[LineProcessModel]:
        stmt = (
            select(LineProcessModel)
            .join(LineProcessModel.process)
            .options(
                selectinload(LineProcessModel.process),
                selectinload(LineProcessModel.line),
                selectinload(LineProcessModel.creator),
            )
            .order_by(ProcessModel.process.desc(), LineProcessModel.created_at.desc())
            .offset(calculateOffset(page=page, page_size=page_size))
            .limit(page_size)
        )
        run_script = await self.session.execute(stmt)
        return run_script.scalars().all()

    async def find_some_by_process_id(self, process_id: int) -> list[LineProcessModel] | None:
        stmt = (
            select(LineProcessModel)
            .where(LineProcessModel.process_id == process_id)
            .options(
                selectinload(LineProcessModel.process),
                selectinload(LineProcessModel.line),
            )
            .order_by(LineProcessModel.created_at.desc())
        )
        run_script = await self.session.execute(stmt)
        return run_script.scalars().all()

    async def find_one_by_id(self, line_process_id: int) -> LineProcessModel | None:
        stmt = (
            select(LineProcessModel)
            .where(LineProcessModel.id == line_process_id)
            .options(
                selectinload(LineProcessModel.process),
                selectinload(LineProcessModel.line),
                selectinload(LineProcessModel.creator),
            )
        )
        run_script = await self.session.execute(stmt)
        return run_script.scalar_one_or_none()

    async def find_one_by_id_and_line_id(
        self, process_id: int, line_id: int
    ) -> LineProcessModel | None:
        stmt = (
            select(LineProcessModel)
            .where(LineProcessModel.process_id == process_id, LineProcessModel.line_id == line_id)
            .options(selectinload(LineProcessModel.process), selectinload(LineProcessModel.line))
        )
        run_script = await self.session.execute(stmt)
        return run_script.scalar_one_or_none()

    async def find_some_by_ids(self, line_process_ids: list[int]) -> list[LineProcessModel]:
        stmt = (
            select(LineProcessModel)
            .where(LineProcessModel.id.in_(line_process_ids))
            .options(selectinload(LineProcessModel.process), selectinload(LineProcessModel.line))
            .order_by(LineProcessModel.created_at.desc())
        )
        run_script = await self.session.execute(stmt)
        return run_script.scalars().all()

    async def delete_one_by_id(self, line_process_id: int) -> None:
        stmt = delete(LineProcessModel).where(LineProcessModel.id == line_process_id)
        await self.session.execute(stmt)
        await self.session.flush()

    async def delete_any_by_ids(self, line_process_ids: list[int]) -> None:
        stmt = delete(LineProcessModel).where(LineProcessModel.id.in_(line_process_ids))
        await self.session.execute(stmt)
        await self.session.flush()
