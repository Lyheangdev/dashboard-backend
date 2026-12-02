from fastapi import HTTPException, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.location.create_location_command import CreateLocationCommand
from src.domain.dtos.location.location_dtos import LocationDto
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.entities.user_entity import UserEntity
from src.domain.enums.authorities_enum import EAction, EResource
from src.domain.services.auditing_service import AudittingService
from src.domain.utils.cache.redis_helper import CacheManager
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.models.location.location_model import LocationModel
from src.infrastructure.repositories.location.location_repository import LocationRepositoy


class CreateLocationHandler:
    def __init__(
        self,
        async_session: AsyncSession,
        cache_manager: CacheManager,
        redis: Redis,
        user: UserEntity,
        auditting_service: AudittingService,
        location_repo: LocationRepositoy,
    ):
        self.async_session = async_session
        self.user = user
        self.redis = redis
        self.auditting_service = auditting_service
        self.cache_manager = cache_manager
        self.location_repo = location_repo

    async def handle(self, command: CreateLocationCommand):
        async with self.async_session.begin():
            location = await self.location_repo.find_location_by_name(name=command.location)

            if location is not None:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT, detail="Location is already existed."
                )

            location_model = LocationModel()
            location_model.location = command.location
            location_model.remark = command.remark
            location_model.creator_id = self.user.id

            result = await self.location_repo.create_location(model=location_model)

            await self.auditting_service.snapshot_auditting(
                name=self.user.full_name,
                role=self.user.role,
                resource=EResource.LOCATION,
                action=EAction.WRITE,
            )

        # log
        setActorContext(user_id=self.user.id)

        return ApiSingletonResponse(
            status="success",
            message="Create location successfully.",
            data=LocationDto(id=result.id, location=result.location, remark=result.remark)
            if result is not None
            else None,
        )
