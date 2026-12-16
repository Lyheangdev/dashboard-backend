from fastapi import HTTPException, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.process.delete_any_processes_command import (
    DeleteAnyProcessesCommand,
)
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.entities.user_entity import UserEntity
from src.domain.enums.authorities_enum import EAction, EResource
from src.domain.services.auditing_service import AudittingService
from src.domain.services.system_cache_service import SystemCacheService
from src.domain.utils.cache.redis_helper import CacheManager
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.repositories.process.process_repository import ProcessRepositoy


class DeleteAnyProcessesHandler:
    def __init__(
        self,
        async_session: AsyncSession,
        cache_manager: CacheManager,
        redis: Redis,
        audittig_service: AudittingService,
        user: UserEntity,
        process_repo: ProcessRepositoy,
        system_cache: SystemCacheService,
    ):
        self.async_session = async_session
        self.user = user
        self.redis = redis
        self.audittig_service = audittig_service
        self.cache_manager = cache_manager
        self.process_repo = process_repo
        self.system_cache = system_cache

    async def handle(self, command: DeleteAnyProcessesCommand):

        async with self.async_session.begin():
            process_models = await self.process_repo.find_any_processes_by_ids(
                process_ids=command.process_ids
            )

            if len(process_models) == 0:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT, detail="Processes are not existed."
                )

            creator_ids = [process.creator_id for process in (process_models or [])]

            # ownership check
            if not all(
                self.user.checkAuthorizedOwnership(user_id=creator_id)
                for creator_id in creator_ids
            ):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Ownership restriction, there are some others's records!.",
                )

            await self.process_repo.delete_any_processes_by_ids(process_ids=command.process_ids)
            await self.audittig_service.snapshot_auditting(
                name=self.user.full_name,
                role=self.user.role,
                resource=EResource.PROCESS,
                action=EAction.DELETE_ALL,
            )

        # --- log
        setActorContext(user_id=self.user.id)
        await self.system_cache.clear_processes_cache()
        await self.system_cache.clear_stats_cache()
        await self.system_cache.clear_summary_yields_cache()

        return ApiSingletonResponse(
            status="success", message="Delete any processes successfully.", data=None
        )
