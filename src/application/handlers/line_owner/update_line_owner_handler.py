from fastapi import HTTPException, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.line_owner.update_line_owner_command import UpdateLineOwnerCommand
from src.domain.dtos.line_owner.line_owner_dtos import UpdateLineOwnerDto
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.entities.user_entity import UserEntity
from src.domain.enums.authorities_enum import EAction, EResource
from src.domain.services.auditing_service import AudittingService
from src.domain.utils.cache.redis_helper import CacheManager
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.repositories.line_owner.line_owner_repository import LineOwnerRepository


class UpdateLineOwnerHandler:
    def __init__(
        self,
        async_session: AsyncSession,
        cache_manager: CacheManager,
        redis: Redis,
        auditting_service: AudittingService,
        user: UserEntity,
        line_owner_repo: LineOwnerRepository,
    ):
        self.async_session = async_session
        self.user = user
        self.redis = redis
        self.auditting_service = auditting_service
        self.cache_manager = cache_manager
        self.line_owner_repo = line_owner_repo

    async def handle(self, command: UpdateLineOwnerCommand):
        async with self.async_session.begin():
            line_owner_model = await self.line_owner_repo.find_line_owner_by_id(
                line_owner_id=command.line_owner_id
            )

            if line_owner_model is None:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Line owner does not exist.",
                )

            # ownership check
            if not self.user.checkAuthorizedOwnership(user_id=line_owner_model.creator_id):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Ownership restriction, you cannot update others' records!",
                )

            model_from_dto = UpdateLineOwnerDto.model_validate(command)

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
                setattr(line_owner_model, field, value)

            await self.async_session.flush()

            await self.auditting_service.snapshot_auditting(
                name=self.user.full_name,
                role=self.user.role,
                resource=EResource.LINE_OWNER,
                action=EAction.UPDATE,
            )

        # log
        setActorContext(user_id=self.user.id)

        return ApiSingletonResponse(
            status="success",
            message="Update line owner successfully.",
            data=None,
        )
