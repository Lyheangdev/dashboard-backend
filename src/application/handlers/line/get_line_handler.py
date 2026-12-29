from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.queries.line.get_line_query import GetLineQuery
from src.domain.dtos.line.line_dtos import LineDto
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.entities.user_entity import UserEntity
from src.domain.utils.cache.redis_helper import CacheManager
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.repositories.line.line_repository import LineRepository


class GetLineHandler:
    def __init__(
        self,
        async_session: AsyncSession,
        cache_manager: CacheManager,
        redis: Redis,
        user: UserEntity,
        line_repo: LineRepository,
    ):
        self.async_session = async_session
        self.user = user
        self.redis = redis
        self.cache_manager = cache_manager
        self.line_repo = line_repo

    async def handle(self, query: GetLineQuery):
        async with self.async_session.begin():
            line = await self.line_repo.find_one_by_id(line_id=query.line_id)

        # log
        setActorContext(user_id=self.user.id)

        return ApiSingletonResponse(
            status="success",
            message="Retrieved line successfully.",
            data=LineDto(
                id=line.id,
                name=line.name,
                note=line.note,
                created_at=line.created_at,
                updated_at=line.updated_at,
                created_by=f"{line.creator.first_name} {line.creator.last_name}",
            )
            if line is not None
            else None,
        )
