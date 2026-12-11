from fastapi import HTTPException, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.project.delete_project_command import DeleteProjectCommand
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.entities.user_entity import UserEntity
from src.domain.enums.authorities_enum import EAction, EResource
from src.domain.services.auditing_service import AudittingService
from src.domain.services.system_cache_service import SystemCacheService
from src.domain.utils.cache.redis_helper import CacheManager
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.repositories.project.project_repository import ProjectRepository


class DeleteProjectHandler:
    def __init__(
        self,
        async_session: AsyncSession,
        cache_manager: CacheManager,
        redis: Redis,
        auditting_service: AudittingService,
        user: UserEntity,
        project_repo: ProjectRepository,
        system_cache: SystemCacheService,
    ):
        self.async_session = async_session
        self.user = user
        self.redis = redis
        self.auditting_service = auditting_service
        self.cache_manager = cache_manager
        self.project_repo = project_repo
        self.system_cache = system_cache

    async def handle(self, command: DeleteProjectCommand):
        async with self.async_session.begin():
            project_model = await self.project_repo.find_project_by_id(
                project_id=command.project_id
            )

            if project_model is None:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Project does not exist.",
                )

            # ownership check
            if not self.user.checkAuthorizedOwnership(user_id=project_model.creator_id):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Ownership restriction, you can not update others's record!.",
                )

            await self.project_repo.delete_project_by_id(project_id=command.project_id)
            await self.auditting_service.snapshot_auditting(
                name=self.user.first_name,
                role=self.user.role,
                resource=EResource.PROJECT,
                action=EAction.DELETE,
            )

        # log
        setActorContext(user_id=self.user.id)

        await self.system_cache.clear_stats_cache()

        return ApiSingletonResponse(
            status="success", message="Delete project successfully.", data=None
        )
