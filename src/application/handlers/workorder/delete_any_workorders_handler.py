from fastapi import HTTPException, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.workorder.delete_any_workorders_command import (
    DeleteAnyWorkordersCommand,
)
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.entities.user_entity import UserEntity
from src.domain.enums.authorities_enum import EAction, EResource
from src.domain.services.auditing_service import AudittingService
from src.domain.services.system_cache_service import SystemCacheService
from src.domain.utils.cache.redis_helper import CacheManager
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.repositories.workorder.workorder_repository import (
    WorkOrderRepository,
)


class DeleteAnyWorkOrders:
    def __init__(
        self,
        async_session: AsyncSession,
        cache_manager: CacheManager,
        redis: Redis,
        audittig_service: AudittingService,
        user: UserEntity,
        workorder_repo: WorkOrderRepository,
        system_cache: SystemCacheService,
    ):
        self.async_session = async_session
        self.user = user
        self.redis = redis
        self.audittig_service = audittig_service
        self.cache_manager = cache_manager
        self.workorder_repo = workorder_repo
        self.system_cache = system_cache

    async def handle(self, command: DeleteAnyWorkordersCommand):
        async with self.async_session.begin():
            workorder_models = await self.workorder_repo.find_any_workorders_by_ids(
                workorder_ids=command.workorder_ids
            )

            if len(workorder_models) == 0:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Workorders do not exist.",
                )

            creator_ids = [workorder.creator_id for workorder in workorder_models]

            # Ownership check
            if not all(
                self.user.checkAuthorizedOwnership(user_id=creator_id)
                for creator_id in creator_ids
            ):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Ownership restriction, there are some others' records!",
                )

            await self.workorder_repo.delete_any_workorders_by_ids(
                workorder_ids=command.workorder_ids
            )

            await self.audittig_service.snapshot_auditting(
                name=self.user.full_name,
                role=self.user.role,
                resource=EResource.WORKORDER,
                action=EAction.DELETE_ALL,
            )

        # Log actor context
        setActorContext(user_id=self.user.id)
        await self.system_cache.clear_stats_cache()
        await self.system_cache.clear_output_config_cache()

        return ApiSingletonResponse(
            status="success",
            message="Delete workorders successfully.",
            data=None,
        )
