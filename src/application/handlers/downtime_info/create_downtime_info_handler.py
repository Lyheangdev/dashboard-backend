from fastapi import HTTPException, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.downtime_info.create_downtime_info_command import (
    CreatDowtimeInfoCommand,
)
from src.domain.dtos.downtime_info.downtime_info_dtos import DowntimeInfoDto
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.entities.user_entity import UserEntity
from src.domain.enums.authorities_enum import EAction, EResource
from src.domain.services.auditing_service import AudittingService
from src.domain.utils.cache.redis_helper import CacheManager
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.models.downtime_info.downtime_info_model import DowntimeInfoModel
from src.infrastructure.repositories.downtime_info.donwtime_repository import (
    DowntimeInfoRepositoy,
)


class CreateDowntimeInfoHandler:
    def __init__(
        self,
        async_session: AsyncSession,
        cache_manager: CacheManager,
        redis: Redis,
        user: UserEntity,
        auditting_service: AudittingService,
        downtime_info_repo: DowntimeInfoRepositoy,
    ):
        self.async_session = async_session
        self.user = user
        self.redis = redis
        self.auditting_service = auditting_service
        self.cache_manager = cache_manager
        self.downtime_info_repo = downtime_info_repo

    async def handle(self, command: CreatDowtimeInfoCommand):
        async with self.async_session.begin():
            downtime_info = await self.downtime_info_repo.find_downtime_info_by_code(
                code=command.code
            )

            if downtime_info is not None:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Downtime info is already existed.",
                )

            downtime_info_model = DowntimeInfoModel()
            downtime_info_model.code = command.code
            downtime_info_model.symptom = command.symptom
            downtime_info_model.remark = command.remark
            downtime_info_model.creator_id = self.user.id

            result = await self.downtime_info_repo.create_downtime_info(model=downtime_info_model)

            await self.auditting_service.snapshot_auditting(
                name=self.user.full_name,
                role=self.user.role,
                resource=EResource.DOWNTIME_INFO,
                action=EAction.WRITE,
            )

        # log
        setActorContext(user_id=self.user.id)

        return ApiSingletonResponse(
            status="success",
            message="Create downtime info successfully.",
            data=DowntimeInfoDto(
                id=result.id, code=result.code, symptom=result.symptom, remark=result.remark
            )
            if result is not None
            else None,
        )
