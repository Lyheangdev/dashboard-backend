from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.utils.pagination_helper import calculateOffset
from src.infrastructure.models.project.project_model import ProjectModel


class ProjectRepository:
    def __init__(self, async_session: AsyncSession):
        self.session = async_session

    # @! Create project
    async def create_project(self, model: ProjectModel):
        self.session.add(model)
        await self.session.flush()
        await self.session.refresh(model)
        return model

    # @! Find all
    async def find_all(self):
        stmt = select(ProjectModel)
        result = await self.session.execute(stmt)
        return result.scalars().all()

    # @! Find all projects
    async def find_all_projects(self, page: int, page_size: int, offset: int = 0):
        stmt = (
            select(ProjectModel)
            .offset(calculateOffset(page=page, page_size=page_size))
            .limit(page_size)
        )
        result = await self.session.execute(stmt)
        return result.scalars().all()

    # @! Find project by id
    async def find_project_by_id(self, project_id: int) -> ProjectModel | None:
        stmt = select(ProjectModel).where(ProjectModel.id == project_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    # @! Find project by name
    async def find_project_by_name(self, name: str) -> ProjectModel | None:
        stmt = select(ProjectModel).where(ProjectModel.name == name)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    # @! Find projects by ids
    async def find_any_projects_by_ids(self, project_ids: list[int]):
        stmt = select(ProjectModel).where(ProjectModel.id.in_(project_ids))
        result = await self.session.execute(stmt)
        return result.scalars().all()

    # @! Delete project by id
    async def delete_project_by_id(self, project_id: int):
        stmt = delete(ProjectModel).where(ProjectModel.id == project_id)
        await self.session.execute(stmt)
        await self.session.flush()

    # @! Delete projects by ids
    async def delete_any_projects_by_ids(self, project_ids: list[int]):
        stmt = delete(ProjectModel).where(ProjectModel.id.in_(project_ids))
        await self.session.execute(stmt)
        await self.session.flush()
