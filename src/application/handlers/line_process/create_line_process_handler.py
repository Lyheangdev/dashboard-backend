from fastapi import HTTPException, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.line_process.create_line_process_command import (
    CreateLineProcessCommand,
)
from src.domain.dtos.line_process.line_process_dtos import LineProcessDto
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.entities.user_entity import UserEntity
from src.domain.enums.authorities_enum import EAction, EResource
from src.domain.services.auditing_service import AudittingService
from src.domain.services.system_cache_service import SystemCacheService
from src.domain.utils.cache.redis_helper import CacheManager
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.models.line_process.line_process_model import LineProcessModel
from src.infrastructure.repositories.line_process.line_process_repository import (
    LineProcessRepository,
)


class CreateLineProcessHandler:
    def __init__(
        self,
        async_session: AsyncSession,
        cache_manager: CacheManager,
        redis: Redis,
        user: UserEntity,
        auditting_service: AudittingService,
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

    async def handle(self, command: CreateLineProcessCommand):
        async with self.async_session.begin():
            line_process = await self.line_process_repo.find_line_process_by_process_and_line(
                process_id=command.process_id, line_id=command.line_id
            )

            if line_process is not None:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Line process already exists.",
                )

            line_process_model = LineProcessModel()
            line_process_model.process_id = command.process_id
            line_process_model.line_id = command.line_id
            line_process_model.status = command.status
            line_process_model.remark = command.remark
            line_process_model.creator_id = self.user.id

            result = await self.line_process_repo.create_line_process(model=line_process_model)

            await self.auditting_service.snapshot_auditting(
                name=self.user.full_name,
                role=self.user.role,
                resource=EResource.LINE_PROCESS,
                action=EAction.WRITE,
            )

        # Log actor context
        setActorContext(user_id=self.user.id)

        await self.system_cache.clear_stats_cache()
        await self.system_cache.clear_line_processes_cache(process_id=command.process_id)

        return ApiSingletonResponse(
            status="success",
            message="Create line process successfully.",
            data=LineProcessDto(
                id=result.id, status=result.status, remark=result.remark, process=None, line=None
            )
            if result is not None
            else None,
        )
