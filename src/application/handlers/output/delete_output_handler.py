from datetime import date

from fastapi import HTTPException, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.output.delete_output_command import DeleteOutputCommand
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.entities.user_entity import UserEntity
from src.domain.enums.authorities_enum import EAction, EResource
from src.domain.services.auditing_service import AudittingService
from src.domain.services.system_cache_service import SystemCacheService
from src.domain.utils.cache.redis_helper import CacheManager
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.repositories.output.output_repository import OutputRepository


class DeleteOutputHandler:
    def __init__(
        self,
        async_session: AsyncSession,
        cache_manager: CacheManager,
        redis: Redis,
        auditting_service: AudittingService,
        user: UserEntity,
        output_repo: OutputRepository,
        system_cache: SystemCacheService,
    ):
        self.async_session = async_session
        self.user = user
        self.redis = redis
        self.auditting_service = auditting_service
        self.cache_manager = cache_manager
        self.output_repo = output_repo
        self.system_cache = system_cache

    async def handle(self, command: DeleteOutputCommand):
        async with self.async_session.begin():
            output_model = await self.output_repo.find_output_by_id(output_id=command.output_id)

            if output_model is None:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Output does not exist.",
                )

            # ownership check
            if not self.user.checkAuthorizedOwnership(user_id=output_model.creator_id):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Only the record owner can perform this action.",
                )

            process_id = output_model.process_id

            await self.output_repo.delete_output_by_id(output_id=command.output_id)

            await self.auditting_service.snapshot_auditting(
                name=self.user.first_name,
                role=self.user.role,
                resource=EResource.OUTPUT,
                action=EAction.DELETE,
            )

        # System automatically set today !
        await self.system_cache.clear_line_processes_cache(process_id=process_id)
        await self.system_cache.clear_outputs_cache(process_id=process_id, today=date.today())
        await self.system_cache.clear_summary_yields_cache()

        # log
        setActorContext(user_id=self.user.id)

        return ApiSingletonResponse(
            status="success",
            message="Delete output successfully.",
            data=None,
        )
