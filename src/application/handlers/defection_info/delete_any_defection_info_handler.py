from fastapi import HTTPException, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.defection_info.delete_any_defection_infos_command import (
    DeleteAnyDefectionInfosCommand,
)
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.entities.user_entity import UserEntity
from src.domain.enums.authorities_enum import EAction, EResource
from src.domain.services.auditing_service import AudittingService
from src.domain.utils.cache.redis_helper import CacheManager
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.repositories.defection_info.defection_info_repository import (
    DefectionInfoRepositoy,
)


class DeleteAnyDefectionInfoInfoHandler:
    def __init__(
        self,
        async_session: AsyncSession,
        cache_manager: CacheManager,
        redis: Redis,
        audittig_service: AudittingService,
        user: UserEntity,
        defection_info_repo: DefectionInfoRepositoy,
    ):
        self.async_session = async_session
        self.user = user
        self.redis = redis
        self.audittig_service = audittig_service
        self.cache_manager = cache_manager
        self.defection_info_repo = defection_info_repo

    async def handle(self, command: DeleteAnyDefectionInfosCommand):
        async with self.async_session.begin():
            defection_info_models = (
                await self.defection_info_repo.find_any_defection_infos_by_ids(
                    defection_info_ids=command.defection_info_ids
                )
            )

            if len(defection_info_models) == 0:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Defection infos are not existed.",
                )

            creator_ids = [
                defectino_info.creator_id for defectino_info in (defection_info_models or [])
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

            await self.defection_info_repo.delete_any_defection_infoes_by_ids(
                defection_info_ids=command.defection_info_ids
            )

            await self.audittig_service.snapshot_auditting(
                name=self.user.full_name,
                role=self.user.role,
                resource=EResource.DEFECTION_INFO,
                action=EAction.DELETE_ALL,
            )

        # log
        setActorContext(user_id=self.user.id)

        return ApiSingletonResponse(
            status="success", message="Delete any defection infos successfully.", data=None
        )
