from fastapi import HTTPException, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.line_process.delete_any_line_processes_command import (
    DeleteAnyLineProcessesCommand,
)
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


class DeleteAnyLineProcessesProcessHandler:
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

    async def handle(self, command: DeleteAnyLineProcessesCommand):
        async with self.async_session.begin():
            line_process_models = await self.line_process_repo.find_any_line_processes_by_ids(
                line_process_ids=command.line_process_ids
            )

            if len(line_process_models) == 0:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Line processes do not exist.",
                )

            creator_ids = [
                line_process.creator_id for line_process in (line_process_models or [])
            ]

            # Ownership check
            if not all(
                self.user.checkAuthorizedOwnership(user_id=creator_id)
                for creator_id in creator_ids
            ):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Ownership restriction, there are some others' records!",
                )

            await self.line_process_repo.delete_any_line_processes_by_ids(
                line_process_ids=command.line_process_ids
            )

            await self.auditting_service.snapshot_auditting(
                name=self.user.full_name,
                role=self.user.role,
                resource=EResource.LINE_PROCESS,
                action=EAction.DELETE_ALL,
            )

        # Log actor context
        setActorContext(user_id=self.user.id)

        await self.system_cache.clear_stats_cache()

        return ApiSingletonResponse(
            status="success",
            message="Delete any line processes successfully.",
            data=None,
        )
