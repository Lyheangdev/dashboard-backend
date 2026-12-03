from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.utils.pagination_helper import calculateOffset
from src.infrastructure.models.line.line_model import LineModel


class LineRepository:
    def __init__(self, async_session: AsyncSession):
        self.session = async_session

    # Create line
    async def create_line(self, model: LineModel) -> LineModel:
        self.session.add(model)
        await self.session.flush()
        await self.session.refresh(model)
        return model

    # Find all lines
    async def find_all_lines(self, page: int, page_size: int, offset: int) -> list[LineModel]:
        return (
            await self.session.scalars(
                select(LineModel)
                .offset(calculateOffset(page=page, page_size=page_size))
                .limit(page_size)
            )
        ).all()

    # Find line by ID
    async def find_line_by_id(self, line_id: int) -> LineModel | None:
        return await self.session.scalar(select(LineModel).where(LineModel.id == line_id))

    # Find line by name
    async def find_line_by_name(self, name: str) -> LineModel | None:
        return await self.session.scalar(select(LineModel).where(LineModel.name == name))

    # Find lines by IDs
    async def find_any_lines_by_ids(self, line_ids: list[int]) -> list[LineModel]:
        return (
            await self.session.scalars(select(LineModel).where(LineModel.id.in_(line_ids)))
        ).all()

    # Delete line by ID
    async def delete_line_by_id(self, line_id: int) -> None:
        await self.session.execute(delete(LineModel).where(LineModel.id == line_id))
        await self.session.flush()

    # Delete lines by IDs
    async def delete_any_lines_by_ids(self, line_ids: list[int]) -> None:
        await self.session.execute(delete(LineModel).where(LineModel.id.in_(line_ids)))
        await self.session.flush()
