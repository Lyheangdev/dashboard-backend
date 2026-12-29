from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.queries.project.get_projects_query import GetProjectsQuery
from src.domain.dtos.project.project_dtos import ProjectDto
from src.domain.dtos.response_dtos import ApiCollectionResponse
from src.domain.entities.user_entity import UserEntity
from src.domain.utils.cache.redis_helper import CacheManager
from src.domain.utils.pagination_helper import calculateOffset, calculatePaginationParmas
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.repositories.project.project_repository import ProjectRepository


class GetProjectsHandler:
    def __init__(
        self,
        async_session: AsyncSession,
        cache_manager: CacheManager,
        redis: Redis,
        user: UserEntity,
        project_repo: ProjectRepository,
    ):
        self.async_session = async_session
        self.user = user
        self.redis = redis
        self.cache_manager = cache_manager
        self.project_repo = project_repo

    async def handle(self, query: GetProjectsQuery):
        async with self.async_session.begin():
            projects = await self.project_repo.find_all_with_pagination(
                page=query.page,
                page_size=query.page_size,
                offset=calculateOffset(page=query.page, page_size=query.page_size),
            )

        # log
        setActorContext(user_id=self.user.id)

        return ApiCollectionResponse(
            status="success",
            message="Retrieve projects successfully.",
            data=[
                ProjectDto(
                    id=p.id,
                    customer_id=p.customer_id,
                    name=p.name,
                    unit_per_hour=p.unit_per_hour,
                    note=p.note,
                    created_at=p.created_at,
                    updated_at=p.updated_at,
                    created_by=f"{p.creator.first_name} {p.creator.last_name}",
                )
                for p in (projects or [])
            ]
            if len(projects) > 0
            else [],
            metadata=calculatePaginationParmas(
                page=query.page, page_size=query.page_size, total=len(projects)
            ),
        )
