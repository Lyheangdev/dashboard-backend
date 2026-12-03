from fastapi import HTTPException, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.line.create_line_command import CreateLineCommand
from src.domain.dtos.line.line_dtos import LineDto
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.entities.user_entity import UserEntity
from src.domain.enums.authorities_enum import EAction, EResource
from src.domain.services.auditing_service import AudittingService
from src.domain.utils.cache.redis_helper import CacheManager
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.models.line.line_model import LineModel
from src.infrastructure.repositories.line.line_repository import LineRepository


class CreateLineHandler:
    def __init__(
        self,
        async_session: AsyncSession,
        cache_manager: CacheManager,
        redis: Redis,
        user: UserEntity,
        auditting_service: AudittingService,
        line_repo: LineRepository,
    ):
        self.async_session = async_session
        self.user = user
        self.redis = redis
        self.auditting_service = auditting_service
        self.cache_manager = cache_manager
        self.line_repo = line_repo

    async def handle(self, command: CreateLineCommand):
        async with self.async_session.begin():
            line = await self.line_repo.find_line_by_name(name=command.name)

            if line is not None:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Line already exists.",
                )

            line_model = LineModel()
            line_model.name = command.name
            line_model.note = command.note
            line_model.creator_id = self.user.id

            result = await self.line_repo.create_line(model=line_model)

            await self.auditting_service.snapshot_auditting(
                name=self.user.full_name,
                role=self.user.role,
                resource=EResource.LINE,
                action=EAction.WRITE,
            )

        # log
        setActorContext(user_id=self.user.id)

        return ApiSingletonResponse(
            status="success",
            message="Create line successfully.",
            data=LineDto(id=result.id, name=result.name, note=result.note)
            if result is not None
            else None,
        )
