from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from src.domain.utils.pagination_helper import calculateOffset
from src.infrastructure.models.project.project_model import ProjectModel


class ProjectRepository:
    def __init__(self, async_session: AsyncSession):
        self.session = async_session

    async def insert_one(self, model: ProjectModel):
        self.session.add(model)
        await self.session.flush()
        await self.session.refresh(model)
        return model

    async def find_all_without_pagination(self):
        stmt = select(ProjectModel).order_by(ProjectModel.created_at.desc())
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def find_all_with_pagination(self, page: int, page_size: int, offset: int = 0):
        stmt = (
            select(ProjectModel)
            .options(joinedload(ProjectModel.creator))
            .order_by(ProjectModel.created_at.desc())
            .offset(calculateOffset(page=page, page_size=page_size))
            .limit(page_size)
        )
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def find_one_by_id(self, project_id: int) -> ProjectModel | None:
        stmt = (
            select(ProjectModel)
            .options(joinedload(ProjectModel.creator))
            .where(ProjectModel.id == project_id)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def find_one_by_name(self, name: str) -> ProjectModel | None:
        stmt = select(ProjectModel).where(ProjectModel.name == name)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def find_some_by_ids(self, project_ids: list[int]):
        stmt = (
            select(ProjectModel)
            .order_by(ProjectModel.created_at.desc())
            .where(ProjectModel.id.in_(project_ids))
        )
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def delete_one_by_id(self, project_id: int):
        stmt = delete(ProjectModel).where(ProjectModel.id == project_id)
        await self.session.execute(stmt)
        await self.session.flush()

    async def delete_any_by_ids(self, project_ids: list[int]):
        stmt = delete(ProjectModel).where(ProjectModel.id.in_(project_ids))
        await self.session.execute(stmt)
        await self.session.flush()
