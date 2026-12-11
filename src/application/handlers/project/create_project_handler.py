from fastapi import HTTPException, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.project.create_project_command import CreateProjectCommand
from src.domain.dtos.project.project_dtos import ProjectDto
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.entities.user_entity import UserEntity
from src.domain.enums.authorities_enum import EAction, EResource
from src.domain.services.auditing_service import AudittingService
from src.domain.services.system_cache_service import SystemCacheService
from src.domain.utils.cache.redis_helper import CacheManager
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.models.project.project_model import ProjectModel
from src.infrastructure.repositories.project.project_repository import ProjectRepository


class CreateProjectHandler:
    def __init__(
        self,
        async_session: AsyncSession,
        cache_manager: CacheManager,
        redis: Redis,
        user: UserEntity,
        auditting_service: AudittingService,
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

    async def handle(self, command: CreateProjectCommand):
        async with self.async_session.begin():
            project = await self.project_repo.find_project_by_name(name=command.name)

            if project is not None:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT, detail="Project already exists."
                )

            project_model = ProjectModel()
            project_model.name = command.name
            project_model.unit_per_hour = command.unit_per_hour
            project_model.customer_id = command.customer_id
            project_model.note = command.note
            project_model.creator_id = self.user.id

            result = await self.project_repo.create_project(model=project_model)

            await self.auditting_service.snapshot_auditting(
                name=self.user.full_name,
                role=self.user.role,
                resource=EResource.PROJECT,
                action=EAction.WRITE,
            )

        # log
        setActorContext(user_id=self.user.id)

        await self.system_cache.clear_stats_cache()

        return ApiSingletonResponse(
            status="success",
            message="Create project successfully.",
            data=ProjectDto(
                id=result.id,
                unit_per_hour=result.unit_per_hour,
                name=result.name,
                note=result.note,
            )
            if result is not None
            else None,
        )
