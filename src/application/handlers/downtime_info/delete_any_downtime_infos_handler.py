from fastapi import HTTPException, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.downtime_info.delete_any_downtime_infos_command import (
    DeleteAnyDowntimeInfosCommand,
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


class DeleteAnyDowntimeInfoHandler:
    def __init__(
        self,
        async_session: AsyncSession,
        cache_manager: CacheManager,
        redis: Redis,
        audittig_service: AudittingService,
        user: UserEntity,
        downtime_info_repo: DowntimeInfoRepositoy,
    ):
        self.async_session = async_session
        self.user = user
        self.redis = redis
        self.audittig_service = audittig_service
        self.cache_manager = cache_manager
        self.downtime_info_repo = downtime_info_repo

    async def handle(self, command: DeleteAnyDowntimeInfosCommand):
        async with self.async_session.begin():
            downtime_info_models = await self.downtime_info_repo.find_any_downtime_infos_by_ids(
                downtime_info_ids=command.downtime_info_ids
            )

            if len(downtime_info_models) == 0:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT, detail="Downtime infos are not existed."
                )

            creator_ids = [
                downtime_info.creator_id for downtime_info in (downtime_info_models or [])
            ]

            # ownership check
            if not all(
                self.user.checkAuthorizedOwnership(user_id=creator_id)
                for creator_id in creator_ids
            ):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Ownership restriction, there are some others's records!.",
                )

            await self.downtime_info_repo.delete_any_downtime_infoes_by_ids(
                downtime_info_ids=command.downtime_info_ids
            )

            await self.audittig_service.snapshot_auditting(
                name=self.user.full_name,
                role=self.user.role,
                resource=EResource.DOWNTIME_INFO,
                action=EAction.DELETE_ALL,
            )

        # log
        setActorContext(user_id=self.user.id)

        return ApiSingletonResponse(
            status="success", message="Delete any downtime infos successfully.", data=None
        )
