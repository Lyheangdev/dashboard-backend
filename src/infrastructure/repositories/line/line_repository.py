from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from src.domain.utils.pagination_helper import calculateOffset
from src.infrastructure.models.line.line_model import LineModel


class LineRepository:
    def __init__(self, async_session: AsyncSession):
        self.session = async_session

    async def insert_one(self, model: LineModel) -> LineModel:
        self.session.add(model)
        await self.session.flush()
        await self.session.refresh(model)
        return model

    async def find_all_with_pagination(
        self, page: int, page_size: int, offset: int
    ) -> list[LineModel]:
        stmt = (
            select(LineModel)
            .options(joinedload(LineModel.creator))
            .order_by(LineModel.created_at.desc())
            .offset(calculateOffset(page=page, page_size=page_size))
            .limit(page_size)
        )
        run_script = await self.session.execute(stmt)
        return run_script.scalars().all()

    async def find_one_by_id(self, line_id: int) -> LineModel | None:
        stmt = (
            select(LineModel)
            .options(joinedload(LineModel.creator))
            .where(LineModel.id == line_id)
        )
        run_script = await self.session.execute(stmt)
        return run_script.scalar_one_or_none()

    async def find_one_by_name(self, name: str) -> LineModel | None:
        stmt = select(LineModel).where(LineModel.name == name)
        run_script = await self.session.execute(stmt)
        return run_script.scalar_one_or_none()

    async def find_some_by_ids(self, line_ids: list[int]) -> list[LineModel]:
        stmt = (
            select(LineModel)
            .where(LineModel.id.in_(line_ids))
            .order_by(LineModel.created_at.desc())
        )
        run_script = await self.session.execute(stmt)
        return run_script.scalars().all()

    async def delete_one_by_id(self, line_id: int) -> None:
        stmt = delete(LineModel).where(LineModel.id == line_id)
        await self.session.execute(stmt)
        await self.session.flush()

    async def delete_any_by_ids(self, line_ids: list[int]) -> None:
        stmt = delete(LineModel).where(LineModel.id.in_(line_ids))
        await self.session.execute(stmt)
        await self.session.flush()
