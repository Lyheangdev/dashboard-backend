from fastapi import HTTPException, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.line_process.update_line_process_command import (
    UpdateLineProcessCommand,
)
from src.domain.dtos.line_process.line_process_dtos import UpdateLineProcessDto
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.entities.user_entity import UserEntity
from src.domain.enums.authorities_enum import EAction, EResource
from src.domain.services.auditing_service import AudittingService
from src.domain.services.system_cache_service import SystemCacheService
from src.domain.utils.cache.redis_helper import CacheManager
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.repositories.line_process.line_process_repository import (
    LineProcessRepository,
)


class UpdateLineProcessHandler:
    def __init__(
        self,
        async_session: AsyncSession,
        cache_manager: CacheManager,
        redis: Redis,
        auditting_service: AudittingService,
        user: UserEntity,
        line_process_repo: LineProcessRepository,
        system_cache: SystemCacheService,
    ):
        self.async_session = async_session
        self.user = user
        self.redis = redis
        self.auditting_service = auditting_service
        self.cache_manager = cache_manager
        self.line_process_repo = line_process_repo
        self.system_cache = system_cache

    async def handle(self, command: UpdateLineProcessCommand):
        async with self.async_session.begin():
            line_process_model = await self.line_process_repo.find_line_process_by_id(
                line_process_id=command.line_process_id
            )

            if line_process_model is None:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Line process does not exist.",
                )

            # Ownership check
            if not self.user.checkAuthorizedOwnership(user_id=line_process_model.creator_id):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Only the record owner can perform this action.",
                )

            model_from_dto = UpdateLineProcessDto.model_validate(command)

            filter_keys = {
                field: value
                for field, value in model_from_dto.model_dump(
                    exclude_unset=True,
                    exclude_none=True,
                ).items()
                if bool(value)
            }

            if len(filter_keys.keys()) == 0:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="There is no field to update!",
                )

            for field, value in filter_keys.items():
                setattr(line_process_model, field, value)

            await self.async_session.flush()

            await self.auditting_service.snapshot_auditting(
                name=self.user.full_name,
                role=self.user.role,
                resource=EResource.LINE_PROCESS,
                action=EAction.UPDATE,
            )

        # Log actor context
        setActorContext(user_id=self.user.id)

        await self.system_cache.clear_line_processes_cache(
            process_id=line_process_model.process_id
        )

        return ApiSingletonResponse(
            status="success",
            message="Update line process successfully.",
            data=None,
        )
