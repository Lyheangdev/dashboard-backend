from fastapi import HTTPException, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.defection_info.delete_defection_info_command import (
    DeleteDefectionInfoCommand,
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


class DeleteDefectionInfoHandler:
    def __init__(
        self,
        async_session: AsyncSession,
        cache_manager: CacheManager,
        redis: Redis,
        auditting_service: AudittingService,
        user: UserEntity,
        defection_info_repo: DefectionInfoRepositoy,
    ):
        self.async_session = async_session
        self.user = user
        self.redis = redis
        self.auditting_service = auditting_service
        self.cache_manager = cache_manager
        self.defection_info_repo = defection_info_repo

    async def handle(self, command: DeleteDefectionInfoCommand):
        async with self.async_session.begin():
            defection_info_model = await self.defection_info_repo.find_defection_info_by_id(
                defection_info_id=command.defection_info_id
            )

            if defection_info_model is None:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT, detail="Defection info is not existed."
                )

            # ownership check
            if not self.user.checkAuthorizedOwnership(user_id=defection_info_model.creator_id):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Ownership restriction, you can not update others's record!.",
                )

            await self.defection_info_repo.delete_defection_info_by_id(
                defection_info_id=command.defection_info_id
            )

            await self.auditting_service.snapshot_auditting(
                name=self.user.first_name,
                role=self.user.role,
                resource=EResource.DEFECTION_INFO,
                action=EAction.DELETE,
            )

        # log
        setActorContext(user_id=self.user.id)

        return ApiSingletonResponse(
            status="success", message="Delete defection info successfully.", data=None
        )
