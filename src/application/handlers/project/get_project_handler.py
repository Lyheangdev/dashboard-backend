from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.queries.project.get_project_query import GetProjectQuery
from src.domain.dtos.project.project_dtos import ProjectDto
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.entities.user_entity import UserEntity
from src.domain.utils.cache.redis_helper import CacheManager
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.repositories.project.project_repository import ProjectRepository


class GetProjectHandler:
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

    async def handle(self, query: GetProjectQuery):
        async with self.async_session.begin():
            project = await self.project_repo.find_one_by_id(project_id=query.project_id)

        # log
        setActorContext(user_id=self.user.id)

        return ApiSingletonResponse(
            status="success",
            message="Retrieved project successfully.",
            data=ProjectDto(
                id=project.id,
                customer_id=project.customer_id,
                name=project.name,
                unit_per_hour=project.unit_per_hour,
                note=project.note,
                created_at=project.created_at,
                updated_at=project.updated_at,
                created_by=f"{project.creator.first_name} {project.creator.last_name}",
            )
            if project is not None
            else None,
        )
