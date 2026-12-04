from fastapi import HTTPException, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.joborder.create_joborder_command import CreateJobOrderCommand
from src.domain.dtos.joborder.joborder_dtos import JobOrderDto
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.entities.user_entity import UserEntity
from src.domain.enums.authorities_enum import EAction, EResource
from src.domain.services.auditing_service import AudittingService
from src.domain.utils.cache.redis_helper import CacheManager
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.models.joborder.joborder_model import JoborderModel
from src.infrastructure.repositories.joborder.joborder_repository import JobOrderRepository


class CreateJobOrderHandler:
    def __init__(
        self,
        async_session: AsyncSession,
        cache_manager: CacheManager,
        redis: Redis,
        user: UserEntity,
        auditting_service: AudittingService,
        joborder_repo: JobOrderRepository,
    ):
        self.async_session = async_session
        self.user = user
        self.redis = redis
        self.auditting_service = auditting_service
        self.cache_manager = cache_manager
        self.joborder_repo = joborder_repo

    async def handle(self, command: CreateJobOrderCommand):
        async with self.async_session.begin():
            joborder = await self.joborder_repo.find_joborder_by_workorder_id_and_code(
                workorder_id=command.workorder_id,
                code=command.code,
            )

            if joborder is not None:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Job order already exists.",
                )

            joborder_model = JoborderModel()
            joborder_model.workorder_id = command.workorder_id
            joborder_model.code = command.code
            joborder_model.status = command.status
            joborder_model.note = command.note
            joborder_model.creator_id = self.user.id

            result = await self.joborder_repo.create_joborder(model=joborder_model)

            await self.auditting_service.snapshot_auditting(
                name=self.user.full_name,
                role=self.user.role,
                resource=EResource.JOBORDER,
                action=EAction.WRITE,
            )

        # log
        setActorContext(user_id=self.user.id)

        return ApiSingletonResponse(
            status="success",
            message="Create job order successfully.",
            data=JobOrderDto(
                id=result.id,
                code=result.code,
                status=result.status,
                note=result.note,
            )
            if result is not None
            else None,
        )
