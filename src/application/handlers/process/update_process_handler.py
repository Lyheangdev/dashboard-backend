from fastapi import HTTPException, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.process.update_process_command import UpdateProcessCommand
from src.domain.dtos.process.process_dtos import UpdateProcessDto
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.entities.user_entity import UserEntity
from src.domain.enums.authorities_enum import EAction, EResource
from src.domain.services.auditing_service import AudittingService
from src.domain.services.system_cache_service import SystemCacheService
from src.domain.utils.cache.redis_helper import CacheManager
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.repositories.process.process_repository import ProcessRepositoy


class UpdateProcessHandler:
    def __init__(
        self,
        async_session: AsyncSession,
        cache_manager: CacheManager,
        redis: Redis,
        auditting_service: AudittingService,
        user: UserEntity,
        process_repo: ProcessRepositoy,
        system_cache: SystemCacheService,
    ):
        self.async_session = async_session
        self.user = user
        self.redis = redis
        self.auditting_service = auditting_service
        self.cache_manager = cache_manager
        self.process_repo = process_repo
        self.system_cache = system_cache

    async def handle(self, command: UpdateProcessCommand):
        async with self.async_session.begin():
            process_model = await self.process_repo.find_process_by_id(
                process_id=command.process_id
            )

            if process_model is None:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT, detail="Process is not existed."
                )

            # ownership check
            if not self.user.checkAuthorizedOwnership(user_id=process_model.creator_id):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Ownership restriction, you can not update others's record!.",
                )

            model_from_dto = UpdateProcessDto.model_validate(command)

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
                setattr(process_model, field, value)

            await self.async_session.flush()

            await self.auditting_service.snapshot_auditting(
                name=self.user.full_name,
                role=self.user.role,
                resource=EResource.PROCESS,
                action=EAction.UPDATE,
            )

        # --- log
        setActorContext(user_id=self.user.id)
        await self.system_cache.clear_processes_cache()

        return ApiSingletonResponse(
            status="success", message="Update process successfully.", data=None
        )
