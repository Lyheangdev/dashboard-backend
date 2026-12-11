from fastapi import HTTPException, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.line_owner.delete_any_line_owners_command import (
    DeleteAnyLineOwnersCommand,
)
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.entities.user_entity import UserEntity
from src.domain.enums.authorities_enum import EAction, EResource
from src.domain.services.auditing_service import AudittingService
from src.domain.services.system_cache_service import SystemCacheService
from src.domain.utils.cache.redis_helper import CacheManager
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.repositories.line_owner.line_owner_repository import LineOwnerRepository


class DeleteAnyLineOwnersHandler:
    def __init__(
        self,
        async_session: AsyncSession,
        cache_manager: CacheManager,
        redis: Redis,
        audittig_service: AudittingService,
        user: UserEntity,
        line_owner_repo: LineOwnerRepository,
        system_cache: SystemCacheService,
    ):
        self.async_session = async_session
        self.user = user
        self.redis = redis
        self.audittig_service = audittig_service
        self.cache_manager = cache_manager
        self.line_owner_repo = line_owner_repo
        self.system_cache = system_cache

    async def handle(self, command: DeleteAnyLineOwnersCommand):
        async with self.async_session.begin():
            line_owner_models = await self.line_owner_repo.find_any_line_owners_by_ids(
                line_owner_ids=command.line_owner_ids
            )

            if len(line_owner_models) == 0:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Line owners do not exist.",
                )

            creator_ids = [line_owner.creator_id for line_owner in (line_owner_models or [])]

            # ownership check
            if not all(
                self.user.checkAuthorizedOwnership(user_id=creator_id)
                for creator_id in creator_ids
            ):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Ownership restriction, there are some others' records!",
                )

            await self.line_owner_repo.delete_any_line_owners_by_ids(
                line_owner_ids=command.line_owner_ids
            )

            await self.audittig_service.snapshot_auditting(
                name=self.user.full_name,
                role=self.user.role,
                resource=EResource.LINE_OWNER,
                action=EAction.DELETE_ALL,
            )

        # log
        setActorContext(user_id=self.user.id)
        await self.system_cache.clear_stats_cache()

        return ApiSingletonResponse(
            status="success",
            message="Delete any line owners successfully.",
            data=None,
        )
