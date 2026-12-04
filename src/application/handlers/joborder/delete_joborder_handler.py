from fastapi import HTTPException, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.joborder.delete_joborder_command import DeleteJobOrderCommand
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.entities.user_entity import UserEntity
from src.domain.enums.authorities_enum import EAction, EResource
from src.domain.services.auditing_service import AudittingService
from src.domain.utils.cache.redis_helper import CacheManager
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.repositories.joborder.joborder_repository import JobOrderRepository


class DeleteJobOrderHandler:
    def __init__(
        self,
        async_session: AsyncSession,
        cache_manager: CacheManager,
        redis: Redis,
        auditting_service: AudittingService,
        user: UserEntity,
        joborder_repo: JobOrderRepository,
    ):
        self.async_session = async_session
        self.user = user
        self.redis = redis
        self.auditting_service = auditting_service
        self.cache_manager = cache_manager
        self.joborder_repo = joborder_repo

    async def handle(self, command: DeleteJobOrderCommand):
        async with self.async_session.begin():
            joborder_model = await self.joborder_repo.find_joborder_by_id(
                joborder_id=command.joborder_id
            )

            if joborder_model is None:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Job order does not exist.",
                )

            # ownership check
            if not self.user.checkAuthorizedOwnership(user_id=joborder_model.creator_id):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Ownership restriction, you cannot update others' records!",
                )

            await self.joborder_repo.delete_joborder_by_id(joborder_id=command.joborder_id)

            await self.auditting_service.snapshot_auditting(
                name=self.user.first_name,
                role=self.user.role,
                resource=EResource.JOBORDER,
                action=EAction.DELETE,
            )

        # log
        setActorContext(user_id=self.user.id)

        return ApiSingletonResponse(
            status="success",
            message="Delete job order successfully.",
            data=None,
        )
