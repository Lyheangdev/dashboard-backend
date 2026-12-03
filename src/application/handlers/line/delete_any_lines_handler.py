from fastapi import HTTPException, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.line.delete_any_lines_command import DeleteAnyLinesCommand
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.entities.user_entity import UserEntity
from src.domain.enums.authorities_enum import EAction, EResource
from src.domain.services.auditing_service import AudittingService
from src.domain.utils.cache.redis_helper import CacheManager
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.repositories.line.line_repository import LineRepository


class DeleteAnyLinesHandler:
    def __init__(
        self,
        async_session: AsyncSession,
        cache_manager: CacheManager,
        redis: Redis,
        audittig_service: AudittingService,
        user: UserEntity,
        line_repo: LineRepository,
    ):
        self.async_session = async_session
        self.user = user
        self.redis = redis
        self.audittig_service = audittig_service
        self.cache_manager = cache_manager
        self.line_repo = line_repo

    async def handle(self, command: DeleteAnyLinesCommand):
        async with self.async_session.begin():
            line_models = await self.line_repo.find_any_lines_by_ids(line_ids=command.line_ids)

            if len(line_models) == 0:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Lines do not exist.",
                )

            creator_ids = [line.creator_id for line in (line_models or [])]

            # ownership check
            if not all(
                self.user.checkAuthorizedOwnership(user_id=creator_id)
                for creator_id in creator_ids
            ):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Ownership restriction, there are some others' records!",
                )

            await self.line_repo.delete_any_lines_by_ids(line_ids=command.line_ids)

            await self.audittig_service.snapshot_auditting(
                name=self.user.full_name,
                role=self.user.role,
                resource=EResource.LINE,
                action=EAction.DELETE_ALL,
            )

        # log
        setActorContext(user_id=self.user.id)

        return ApiSingletonResponse(
            status="success",
            message="Delete any lines successfully.",
            data=None,
        )
