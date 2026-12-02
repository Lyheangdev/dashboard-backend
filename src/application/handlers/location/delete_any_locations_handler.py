from fastapi import HTTPException, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.location.delete_any_locations_command import (
    DeleteAnyLocationsCommand,
)
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.entities.user_entity import UserEntity
from src.domain.enums.authorities_enum import EAction, EResource
from src.domain.services.auditing_service import AudittingService
from src.domain.utils.cache.redis_helper import CacheManager
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.repositories.location.location_repository import LocationRepositoy


class DeleteAnyLocationsHandler:
    def __init__(
        self,
        async_session: AsyncSession,
        cache_manager: CacheManager,
        redis: Redis,
        audittig_service: AudittingService,
        user: UserEntity,
        location_repo: LocationRepositoy,
    ):
        self.async_session = async_session
        self.user = user
        self.redis = redis
        self.audittig_service = audittig_service
        self.cache_manager = cache_manager
        self.location_repo = location_repo

    async def handle(self, command: DeleteAnyLocationsCommand):
        async with self.async_session.begin():
            location_models = await self.location_repo.find_any_locations_by_ids(
                location_ids=command.location_ids
            )

            if len(location_models) == 0:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT, detail="Locations are not existed."
                )

            creator_ids = [location.creator_id for location in (location_models or [])]

            # ownership check
            if not all(
                self.user.checkAuthorizedOwnership(user_id=creator_id)
                for creator_id in creator_ids
            ):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Ownership restriction, there are some others's records!.",
                )

            await self.location_repo.delete_any_locations_by_ids(
                location_ids=command.location_ids
            )

            await self.audittig_service.snapshot_auditting(
                name=self.user.full_name,
                role=self.user.role,
                resource=EResource.LOCATION,
                action=EAction.DELETE_ALL,
            )

        # log
        setActorContext(user_id=self.user.id)

        return ApiSingletonResponse(
            status="success", message="Delete any locations successfully.", data=None
        )
