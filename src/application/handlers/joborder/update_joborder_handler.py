from fastapi import HTTPException, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.joborder.update_joborder_command import UpdateJobOrderCommand
from src.domain.dtos.joborder.joborder_dtos import UpdateJobOrderDto
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.entities.user_entity import UserEntity
from src.domain.enums.authorities_enum import EAction, EResource
from src.domain.services.auditing_service import AudittingService
from src.domain.utils.cache.redis_helper import CacheManager
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.repositories.joborder.joborder_repository import JobOrderRepository


class UpdateJobOrderHandler:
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

    async def handle(self, command: UpdateJobOrderCommand):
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

            model_from_dto = UpdateJobOrderDto.model_validate(command)

            filter_keys = {
                field: value
                for field, value in model_from_dto.model_dump(
                    exclude_unset=True,
                    exclude_none=True,
                ).items()
                if bool(value)
            }

            if len(filter_keys.keys()) == 0:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="There is no field to update!",
                )

            for field, value in filter_keys.items():
                setattr(joborder_model, field, value)

            await self.async_session.flush()

            await self.auditting_service.snapshot_auditting(
                name=self.user.full_name,
                role=self.user.role,
                resource=EResource.JOBORDER,
                action=EAction.UPDATE,
            )

        # log
        setActorContext(user_id=self.user.id)

        return ApiSingletonResponse(
            status="success",
            message="Update job order successfully.",
            data=None,
        )
