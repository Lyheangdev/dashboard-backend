from fastapi import HTTPException, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.defection_info.create_defection_info_command import (
    CreateDefectionInfoCommand,
)
from src.domain.dtos.defection_info.defection_info_dtos import DefectionInfoDto
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.entities.user_entity import UserEntity
from src.domain.enums.authorities_enum import EAction, EResource
from src.domain.services.auditing_service import AudittingService
from src.domain.utils.cache.redis_helper import CacheManager
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.models.defection_info.defection_info_model import DefectionInfoModel
from src.infrastructure.repositories.defection_info.defection_info_repository import (
    DefectionInfoRepositoy,
)


class CreateDefectionInfoHandler:
    def __init__(
        self,
        async_session: AsyncSession,
        cache_manager: CacheManager,
        redis: Redis,
        user: UserEntity,
        auditting_service: AudittingService,
        defection_info_repo: DefectionInfoRepositoy,
    ):
        self.async_session = async_session
        self.user = user
        self.redis = redis
        self.auditting_service = auditting_service
        self.cache_manager = cache_manager
        self.defection_info_repo = defection_info_repo

    async def handle(self, command: CreateDefectionInfoCommand):
        async with self.async_session.begin():
            defection_info = await self.defection_info_repo.find_defection_info_by_mode(
                mode=command.mode
            )

            if defection_info is not None:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Defection info is already existed.",
                )

            defection_info_model = DefectionInfoModel()
            defection_info_model.mode = command.mode
            defection_info_model.note = command.note
            defection_info_model.creator_id = self.user.id

            result = await self.defection_info_repo.create_defection_info(
                model=defection_info_model
            )

            await self.auditting_service.snapshot_auditting(
                name=self.user.full_name,
                role=self.user.role,
                resource=EResource.DEFECTION_INFO,
                action=EAction.WRITE,
            )

        # log
        setActorContext(user_id=self.user.id)

        return ApiSingletonResponse(
            status="success",
            message="Create defection info successfully.",
            data=DefectionInfoDto(id=result.id, mode=result.mode, note=result.note)
            if result is not None
            else None,
        )
