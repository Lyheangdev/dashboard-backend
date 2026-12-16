from fastapi import HTTPException, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.process.delete_process_command import DeleteProcessCommand
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.entities.user_entity import UserEntity
from src.domain.enums.authorities_enum import EAction, EResource
from src.domain.services.auditing_service import AudittingService
from src.domain.services.system_cache_service import SystemCacheService
from src.domain.utils.cache.redis_helper import CacheManager
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.repositories.process.process_repository import ProcessRepositoy


class DeleteProcessHandler:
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

    async def handle(self, command: DeleteProcessCommand):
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

            await self.process_repo.delete_process_by_id(process_id=command.process_id)
            await self.auditting_service.snapshot_auditting(
                name=self.user.first_name,
                role=self.user.role,
                resource=EResource.PROCESS,
                action=EAction.DELETE,
            )

        # log
        setActorContext(user_id=self.user.id)
        await self.system_cache.clear_processes_cache()
        await self.system_cache.clear_stats_cache()
        await self.system_cache.clear_summary_yields_cache()

        return ApiSingletonResponse(
            status="success", message="Delete process successfully.", data=None
        )
