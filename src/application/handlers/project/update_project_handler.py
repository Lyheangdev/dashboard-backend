from fastapi import HTTPException, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.project.update_project_command import UpdateProjectCommand
from src.domain.dtos.project.project_dtos import UpdateProjectDto
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.entities.user_entity import UserEntity
from src.domain.enums.authorities_enum import EAction, EResource
from src.domain.services.auditing_service import AudittingService
from src.domain.utils.cache.redis_helper import CacheManager
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.repositories.project.project_repository import ProjectRepository


class UpdateProjectHandler:
    def __init__(
        self,
        async_session: AsyncSession,
        cache_manager: CacheManager,
        redis: Redis,
        auditting_service: AudittingService,
        user: UserEntity,
        project_repo: ProjectRepository,
    ):
        self.async_session = async_session
        self.user = user
        self.redis = redis
        self.auditting_service = auditting_service
        self.cache_manager = cache_manager
        self.project_repo = project_repo

    async def handle(self, command: UpdateProjectCommand):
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

            model_from_dto = UpdateProjectDto.model_validate(command)

            filter_keys = {
                field: value
                for field, value in model_from_dto.model_dump(
                    exclude_unset=True, exclude_none=True
                ).items()
                if bool(value)
            }

            if len(filter_keys.keys()) == 0:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="There is not field to update!",
                )

            for field, value in filter_keys.items():
                setattr(project_model, field, value)

            await self.async_session.flush()

            await self.auditting_service.snapshot_auditting(
                name=self.user.full_name,
                role=self.user.role,
                resource=EResource.PROJECT,
                action=EAction.UPDATE,
            )

        # log
        setActorContext(user_id=self.user.id)

        return ApiSingletonResponse(
            status="success", message="Update project successfully.", data=None
        )
