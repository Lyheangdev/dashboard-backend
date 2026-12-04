from fastapi import HTTPException, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.joborder.delete_any_joborders_command import (
    DeleteAnyJobOrdersCommand,
)
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.entities.user_entity import UserEntity
from src.domain.enums.authorities_enum import EAction, EResource
from src.domain.services.auditing_service import AudittingService
from src.domain.utils.cache.redis_helper import CacheManager
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.repositories.joborder.joborder_repository import JobOrderRepository


class DeleteAnyJobOrdersHandler:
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

    async def handle(self, command: DeleteAnyJobOrdersCommand):
        async with self.async_session.begin():
            joborder_models = await self.joborder_repo.find_any_joborders_by_ids(
                joborder_ids=command.joborder_ids
            )

            if len(joborder_models) == 0:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Job orders do not exist.",
                )

            creator_ids = [joborder.creator_id for joborder in joborder_models]

            # ownership check
            if not all(
                self.user.checkAuthorizedOwnership(user_id=creator_id)
                for creator_id in creator_ids
            ):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Ownership restriction, there are some others' records!",
                )

            await self.joborder_repo.delete_any_joborders_by_ids(
                joborder_ids=command.joborder_ids
            )

            await self.auditting_service.snapshot_auditting(
                name=self.user.full_name,
                role=self.user.role,
                resource=EResource.JOBORDER,
                action=EAction.DELETE_ALL,
            )

        # log
        setActorContext(user_id=self.user.id)

        return ApiSingletonResponse(
            status="success",
            message="Delete any job orders successfully.",
            data=None,
        )
