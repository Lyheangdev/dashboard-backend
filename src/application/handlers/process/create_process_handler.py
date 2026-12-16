from fastapi import HTTPException, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.process.create_process_command import CreateProcessCommand
from src.domain.dtos.process.process_dtos import ProcessDto
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.entities.user_entity import UserEntity
from src.domain.enums.authorities_enum import EAction, EResource
from src.domain.services.auditing_service import AudittingService
from src.domain.services.system_cache_service import SystemCacheService
from src.domain.utils.cache.cache_key import CacheKey
from src.domain.utils.cache.redis_helper import CacheManager
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.models.process.process_model import ProcessModel
from src.infrastructure.repositories.process.process_repository import ProcessRepositoy


class CreateProcessHandler:
    def __init__(
        self,
        async_session: AsyncSession,
        cache_manager: CacheManager,
        redis: Redis,
        user: UserEntity,
        auditting_service: AudittingService,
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

    async def handle(self, command: CreateProcessCommand):
        async with self.async_session.begin():
            process = await self.process_repo.find_process_by_name(name=command.process)

            if process is not None:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT, detail="Process is already existed."
                )

            process_model = ProcessModel()
            process_model.process = command.process
            process_model.note = command.note
            process_model.creator_id = self.user.id

            result = await self.process_repo.create_process(model=process_model)

            await self.auditting_service.snapshot_auditting(
                name=self.user.full_name,
                role=self.user.role,
                resource=EResource.PROCESS,
                action=EAction.WRITE,
            )

        # log
        setActorContext(user_id=self.user.id)
        await self.system_cache.clear_processes_cache()
        await self.system_cache.clear_stats_cache()
        await self.system_cache.clear_summary_yields_cache()

        return ApiSingletonResponse(
            status="success",
            message="Create process successfully.",
            data=ProcessDto(id=result.id, process=result.process, note=result.note)
            if result is not None
            else None,
        )
