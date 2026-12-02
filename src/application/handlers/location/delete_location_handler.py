from fastapi import HTTPException, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.location.delete_location_command import DeleteLocationCommand
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.entities.user_entity import UserEntity
from src.domain.enums.authorities_enum import EAction, EResource
from src.domain.services.auditing_service import AudittingService
from src.domain.utils.cache.redis_helper import CacheManager
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.repositories.location.location_repository import LocationRepositoy


class DeleteLocationHandler:
    def __init__(
        self,
        async_session: AsyncSession,
        cache_manager: CacheManager,
        redis: Redis,
        auditting_service: AudittingService,
        user: UserEntity,
        location_repo: LocationRepositoy,
    ):
        self.async_session = async_session
        self.user = user
        self.redis = redis
        self.auditting_service = auditting_service
        self.cache_manager = cache_manager
        self.location_repo = location_repo

    async def handle(self, command: DeleteLocationCommand):
        async with self.async_session.begin():
            location_model = await self.location_repo.find_location_by_id(
                location_id=command.location_id
            )

            if location_model is None:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT, detail="Location is not existed."
                )

            # ownership check
            if not self.user.checkAuthorizedOwnership(user_id=location_model.creator_id):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Ownership restriction, you can not update others's record!.",
                )

            await self.location_repo.delete_location_by_id(location_id=command.location_id)
            await self.auditting_service.snapshot_auditting(
                name=self.user.first_name,
                role=self.user.role,
                resource=EResource.LOCATION,
                action=EAction.DELETE,
            )

        # log
        setActorContext(user_id=self.user.id)

        return ApiSingletonResponse(
            status="success", message="Delete location successfully.", data=None
        )
