from fastapi import HTTPException, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.workorder.create_workorder_command import CreateWorkorderCommand
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.dtos.workorder.workorder_dtos import WorkOrderDto
from src.domain.entities.user_entity import UserEntity
from src.domain.enums.authorities_enum import EAction, EResource
from src.domain.services.auditing_service import AudittingService
from src.domain.services.system_cache_service import SystemCacheService
from src.domain.utils.cache.redis_helper import CacheManager
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.models.workorder.workorder_model import WorkorderModel
from src.infrastructure.repositories.workorder.workorder_repository import WorkOrderRepository


class CreateWorkOrderHandler:
    def __init__(
        self,
        async_session: AsyncSession,
        cache_manager: CacheManager,
        redis: Redis,
        user: UserEntity,
        auditting_service: AudittingService,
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

    async def handle(self, command: CreateWorkorderCommand):
        async with self.async_session.begin():
            workorder = await self.workorder_repo.find_one_by_params(
                project_id=command.project_id, code=command.code
            )

            if workorder is not None:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Work order already exists.",
                )

            workorder_model = WorkorderModel()
            workorder_model.project_id = command.project_id
            workorder_model.code = command.code
            workorder_model.status = command.status
            workorder_model.qty = command.qty
            workorder_model.note = command.note
            workorder_model.creator_id = self.user.id

            result = await self.workorder_repo.insert_one(model=workorder_model)

            await self.auditting_service.snapshot_auditting(
                name=self.user.full_name,
                role=self.user.role,
                resource=EResource.WORKORDER,
                action=EAction.WRITE,
            )

        # log
        setActorContext(user_id=self.user.id)
        await self.system_cache.clear_stats_cache()
        await self.system_cache.clear_output_config_cache()

        return ApiSingletonResponse(
            status="success",
            message="Create work order successfully.",
            data=WorkOrderDto(
                id=result.id,
                code=result.code,
                status=result.status,
                qty=result.qty,
                note=result.note,
            )
            if result is not None
            else None,
        )
