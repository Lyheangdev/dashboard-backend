from fastapi import HTTPException, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.workorder.delete_workorder_command import DeleteWorkorderCommand
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.entities.user_entity import UserEntity
from src.domain.enums.authorities_enum import EAction, EResource
from src.domain.services.auditing_service import AudittingService
from src.domain.services.system_cache_service import SystemCacheService
from src.domain.utils.cache.redis_helper import CacheManager
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.repositories.workorder.workorder_repository import WorkOrderRepository


class DeleteWorkorderHandler:
    def __init__(
        self,
        async_session: AsyncSession,
        cache_manager: CacheManager,
        redis: Redis,
        auditting_service: AudittingService,
        user: UserEntity,
        workorder_repo: WorkOrderRepository,
        system_cache: SystemCacheService,
    ):
        self.async_session = async_session
        self.user = user
        self.redis = redis
        self.auditting_service = auditting_service
        self.cache_manager = cache_manager
        self.workorder_repo = workorder_repo
        self.system_cache = system_cache

    async def handle(self, command: DeleteWorkorderCommand):
        async with self.async_session.begin():
            workorder_model = await self.workorder_repo.find_workorder_by_id(
                workorder_id=command.workorder_id
            )

            if workorder_model is None:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Workorder does not exist.",
                )

            # Ownership check
            if not self.user.checkAuthorizedOwnership(user_id=workorder_model.creator_id):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Only the record owner can perform this action.",
                )

            await self.workorder_repo.delete_workorder_by_id(workorder_id=command.workorder_id)

            await self.auditting_service.snapshot_auditting(
                name=self.user.first_name,
                role=self.user.role,
                resource=EResource.WORKORDER,
                action=EAction.DELETE,
            )

        # Log actor context
        setActorContext(user_id=self.user.id)
        await self.system_cache.clear_stats_cache()
        await self.system_cache.clear_output_config_cache()

        return ApiSingletonResponse(
            status="success",
            message="Delete workorder successfully.",
            data=None,
        )
