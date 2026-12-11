from fastapi import HTTPException, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.output.delete_any_outputs_command import DeleteAnyOutputsCommand
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.entities.user_entity import UserEntity
from src.domain.enums.authorities_enum import EAction, EResource
from src.domain.services.auditing_service import AudittingService
from src.domain.services.system_cache_service import SystemCacheService
from src.domain.utils.cache.redis_helper import CacheManager
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.repositories.output.output_repository import OutputRepository

# @! We haven't do anything realtime synchorization with SSE to client for delete many yet


class DeleteAnyOutputsHandler:
    def __init__(
        self,
        async_session: AsyncSession,
        cache_manager: CacheManager,
        redis: Redis,
        audittig_service: AudittingService,
        user: UserEntity,
        output_repo: OutputRepository,
        system_cache: SystemCacheService,
    ):
        self.async_session = async_session
        self.user = user
        self.redis = redis
        self.audittig_service = audittig_service
        self.cache_manager = cache_manager
        self.output_repo = output_repo
        self.system_cache = system_cache

    async def handle(self, command: DeleteAnyOutputsCommand):
        async with self.async_session.begin():
            output_models = await self.output_repo.find_any_outputs_by_ids(
                output_ids=command.output_ids
            )

            if len(output_models) == 0:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Outputs do not exist.",
                )

            creator_ids = [output.creator_id for output in (output_models or [])]

            # ownership check
            if not all(
                self.user.checkAuthorizedOwnership(user_id=creator_id)
                for creator_id in creator_ids
            ):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Ownership restriction, there are some others' records!",
                )

            await self.output_repo.delete_any_outputs_by_ids(output_ids=command.output_ids)

            await self.audittig_service.snapshot_auditting(
                name=self.user.full_name,
                role=self.user.role,
                resource=EResource.OUTPUT,
                action=EAction.DELETE_ALL,
            )

        await self.system_cache.clear_summary_yields_cache()

        # log
        setActorContext(user_id=self.user.id)

        return ApiSingletonResponse(
            status="success",
            message="Delete any outputs successfully.",
            data=None,
        )
