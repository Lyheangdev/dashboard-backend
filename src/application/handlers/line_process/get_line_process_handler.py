from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.queries.line_process.get_line_process_query import (
    GetLineProcessQuery,
)
from src.domain.dtos.line.line_dtos import LineDto
from src.domain.dtos.line_process.line_process_dtos import LineProcessDto
from src.domain.dtos.process.process_dtos import ProcessDto
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.entities.user_entity import UserEntity
from src.domain.utils.cache.redis_helper import CacheManager
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.repositories.line_process.line_process_repository import (
    LineProcessRepository,
)


class GetLineProcessHandler:
    def __init__(
        self,
        async_session: AsyncSession,
        cache_manager: CacheManager,
        redis: Redis,
        user: UserEntity,
        line_process_repo: LineProcessRepository,
    ):
        self.async_session = async_session
        self.user = user
        self.redis = redis
        self.cache_manager = cache_manager
        self.line_process_repo = line_process_repo

    async def handle(self, query: GetLineProcessQuery):
        async with self.async_session.begin():
            line_process = await self.line_process_repo.find_one_by_id(
                line_process_id=query.line_process_id
            )

        # Log actor context
        setActorContext(user_id=self.user.id)

        return ApiSingletonResponse(
            status="success",
            message="Retrieved line process successfully.",
            data=LineProcessDto(
                id=line_process.id,
                status=line_process.status,
                remark=line_process.remark,
                process=ProcessDto(
                    id=line_process.process.id,
                    process=line_process.process.process,
                    note=line_process.process.note,
                )
                if line_process.process is not None
                else None,
                line=LineDto(
                    id=line_process.line.id,
                    name=line_process.line.name,
                    note=line_process.line.note,
                )
                if line_process.line is not None
                else None,
                created_at=line_process.created_at,
                updated_at=line_process.updated_at,
                created_by=f"{line_process.creator.first_name} {line_process.creator.last_name}",
            )
            if line_process is not None
            else None,
        )
