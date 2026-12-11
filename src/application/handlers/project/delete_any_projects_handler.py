from fastapi import HTTPException, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.project.delete_any_projects_command import DeleteAnyProjectsCommand
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.entities.user_entity import UserEntity
from src.domain.enums.authorities_enum import EAction, EResource
from src.domain.services.auditing_service import AudittingService
from src.domain.services.system_cache_service import SystemCacheService
from src.domain.utils.cache.redis_helper import CacheManager
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.repositories.project.project_repository import ProjectRepository


class DeleteAnyProjectsHandler:
    def __init__(
        self,
        async_session: AsyncSession,
        cache_manager: CacheManager,
        redis: Redis,
        audittig_service: AudittingService,
        user: UserEntity,
        project_repo: ProjectRepository,
        system_cache: SystemCacheService,
    ):
        self.async_session = async_session
        self.user = user
        self.redis = redis
        self.audittig_service = audittig_service
        self.cache_manager = cache_manager
        self.project_repo = project_repo
        self.system_cache = system_cache

    async def handle(self, command: DeleteAnyProjectsCommand):
        async with self.async_session.begin():
            project_models = await self.project_repo.find_any_projects_by_ids(
                project_ids=command.project_ids
            )

            if len(project_models) == 0:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Projects do not exist.",
                )

            creator_ids = [project.creator_id for project in (project_models or [])]

            # ownership check
            if not all(
                self.user.checkAuthorizedOwnership(user_id=creator_id)
                for creator_id in creator_ids
            ):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Ownership restriction, there are some others's records!.",
                )

            await self.project_repo.delete_any_projects_by_ids(project_ids=command.project_ids)

            await self.audittig_service.snapshot_auditting(
                name=self.user.full_name,
                role=self.user.role,
                resource=EResource.PROJECT,
                action=EAction.DELETE_ALL,
            )

        # log
        setActorContext(user_id=self.user.id)

        await self.system_cache.clear_stats_cache()

        return ApiSingletonResponse(
            status="success",
            message="Delete any projects successfully.",
            data=None,
        )
