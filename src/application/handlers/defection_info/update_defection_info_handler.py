from fastapi import HTTPException, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.defection_info.update_defection_info_command import (
    UpdateDefectionInfoCommand,
)
from src.domain.dtos.defection_info.defection_info_dtos import UpdateDefectionInfoDto
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.entities.user_entity import UserEntity
from src.domain.enums.authorities_enum import EAction, EResource
from src.domain.services.auditing_service import AudittingService
from src.domain.utils.cache.redis_helper import CacheManager
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.repositories.defection_info.defection_info_repository import (
    DefectionInfoRepositoy,
)


class UpdateDefectionInfoHandler:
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

    async def handle(self, command: UpdateDefectionInfoCommand):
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

            model_from_dto = UpdateDefectionInfoDto.model_validate(command)

            filter_keys = {
                field: value
                for field, value in model_from_dto.model_dump(
                    exclude_unset=True, exclude_none=True
                ).items()
                if bool(value)
            }

            if len(filter_keys.keys()) == 0:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="There is no field to update!",
                )

            for field, value in filter_keys.items():
                setattr(defection_info_model, field, value)

            await self.async_session.flush()

            await self.auditting_service.snapshot_auditting(
                name=self.user.full_name,
                role=self.user.role,
                resource=EResource.DEFECTION_INFO,
                action=EAction.UPDATE,
            )

        # log
        setActorContext(user_id=self.user.id)

        return ApiSingletonResponse(
            status="success", message="Update defectionƒ info successfully.", data=None
        )
