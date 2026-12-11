from fastapi import HTTPException, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.line_owner.delete_line_owner_command import DeleteLineOwnerCommand
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.entities.user_entity import UserEntity
from src.domain.enums.authorities_enum import EAction, EResource
from src.domain.services.auditing_service import AudittingService
from src.domain.services.system_cache_service import SystemCacheService
from src.domain.utils.cache.redis_helper import CacheManager
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.repositories.line_owner.line_owner_repository import LineOwnerRepository


class DeleteLineOwnerHandler:
    def __init__(
        self,
        async_session: AsyncSession,
        cache_manager: CacheManager,
        redis: Redis,
        auditting_service: AudittingService,
        user: UserEntity,
        line_owner_repo: LineOwnerRepository,
        system_cache: SystemCacheService,
    ):
        self.async_session = async_session
        self.user = user
        self.redis = redis
        self.auditting_service = auditting_service
        self.cache_manager = cache_manager
        self.line_owner_repo = line_owner_repo
        self.system_cache = system_cache

    async def handle(self, command: DeleteLineOwnerCommand):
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
                    detail="Only the record owner can perform this action.",
                )

            await self.line_owner_repo.delete_line_owner_by_id(
                line_owner_id=command.line_owner_id
            )

            await self.auditting_service.snapshot_auditting(
                name=self.user.first_name,
                role=self.user.role,
                resource=EResource.LINE_OWNER,
                action=EAction.DELETE,
            )

        # log
        setActorContext(user_id=self.user.id)
        await self.system_cache.clear_stats_cache()
        
        return ApiSingletonResponse(
            status="success",
            message="Delete line owner successfully.",
            data=None,
        )
