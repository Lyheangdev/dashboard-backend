from fastapi import HTTPException, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.downtime_info.delete_downtime_info_command import (
    DeleteDowntimeInfoCommand,
)
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.entities.user_entity import UserEntity
from src.domain.enums.authorities_enum import EAction, EResource
from src.domain.services.auditing_service import AudittingService
from src.domain.utils.cache.redis_helper import CacheManager
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.repositories.downtime_info.donwtime_repository import (
    DowntimeInfoRepositoy,
)


class DeleteDowntimeInfoHandler:
    def __init__(
        self,
        async_session: AsyncSession,
        cache_manager: CacheManager,
        redis: Redis,
        auditting_service: AudittingService,
        user: UserEntity,
        downtime_info_repo: DowntimeInfoRepositoy,
    ):
        self.async_session = async_session
        self.user = user
        self.redis = redis
        self.auditting_service = auditting_service
        self.cache_manager = cache_manager
        self.downtime_info_repo = downtime_info_repo

    async def handle(self, command: DeleteDowntimeInfoCommand):
        async with self.async_session.begin():
            downtime_info_model = await self.downtime_info_repo.find_downtime_info_by_id(
                downtime_info_id=command.downtime_info_id
            )

            if downtime_info_model is None:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT, detail="Downtime info is not existed."
                )

            # ownership check
            if not self.user.checkAuthorizedOwnership(user_id=downtime_info_model.creator_id):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Ownership restriction, you can not update others's record!.",
                )

            await self.downtime_info_repo.delete_downtime_info_by_id(
                downtime_info_id=command.downtime_info_id
            )
            await self.auditting_service.snapshot_auditting(
                name=self.user.first_name,
                role=self.user.role,
                resource=EResource.DOWNTIME_INFO,
                action=EAction.DELETE,
            )

        # log
        setActorContext(user_id=self.user.id)

        return ApiSingletonResponse(
            status="success", message="Delete downtime info successfully.", data=None
        )
