from fastapi import HTTPException, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.line_owner.create_line_owner_command import CreateLineOwnerCommand
from src.domain.dtos.line_owner.line_owner_dtos import LineOwnerDto
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.entities.user_entity import UserEntity
from src.domain.enums.authorities_enum import EAction, EResource
from src.domain.services.auditing_service import AudittingService
from src.domain.services.system_cache_service import SystemCacheService
from src.domain.utils.cache.redis_helper import CacheManager
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.models.line_owner.line_owner_model import LineOwnerModel
from src.infrastructure.repositories.line_owner.line_owner_repository import LineOwnerRepository


class CreateLineOwnerHandler:
    def __init__(
        self,
        async_session: AsyncSession,
        cache_manager: CacheManager,
        redis: Redis,
        user: UserEntity,
        auditting_service: AudittingService,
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

    async def handle(self, command: CreateLineOwnerCommand):
        async with self.async_session.begin():
            line_owner = await self.line_owner_repo.find_line_owner_by_owner_and_line_process(
                owner_id=command.owner_id, line_process_id=command.line_process_id
            )

            if line_owner is not None:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Line owner already exists.",
                )

            line_owner_model = LineOwnerModel()
            line_owner_model.owner_id = command.owner_id
            line_owner_model.line_process_id = command.line_process_id
            line_owner_model.remark = command.remark
            line_owner_model.creator_id = self.user.id

            result = await self.line_owner_repo.create_line_owner(model=line_owner_model)

            await self.auditting_service.snapshot_auditting(
                name=self.user.full_name,
                role=self.user.role,
                resource=EResource.LINE_OWNER,
                action=EAction.WRITE,
            )

        # log
        setActorContext(user_id=self.user.id)
        await self.system_cache.clear_stats_cache()

        return ApiSingletonResponse(
            status="success",
            message="Create line owner successfully.",
            data=LineOwnerDto(id=result.id, remark=result.remark, owner=None, line=None)
            if result is not None
            else None,
        )
