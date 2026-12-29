from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.queries.line.get_lines_query import GetLinesQuery
from src.domain.dtos.line.line_dtos import LineDto
from src.domain.dtos.response_dtos import ApiCollectionResponse
from src.domain.entities.user_entity import UserEntity
from src.domain.utils.cache.redis_helper import CacheManager
from src.domain.utils.pagination_helper import calculateOffset, calculatePaginationParmas
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.repositories.line.line_repository import LineRepository


class GetLinesHandler:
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

    async def handle(self, query: GetLinesQuery):
        async with self.async_session.begin():
            lines = await self.line_repo.find_all_with_pagination(
                page=query.page,
                page_size=query.page_size,
                offset=calculateOffset(
                    page=query.page,
                    page_size=query.page_size,
                ),
            )

        # log
        setActorContext(user_id=self.user.id)

        return ApiCollectionResponse(
            status="success",
            message="Retrieved lines successfully.",
            data=[
                LineDto(
                    id=m.id,
                    name=m.name,
                    note=m.note,
                    created_at=m.created_at,
                    updated_at=m.updated_at,
                    created_by=f"{m.creator.first_name} {m.creator.last_name}",
                )
                for m in (lines or [])
            ]
            if len(lines) > 0
            else [],
            metadata=calculatePaginationParmas(
                page=query.page,
                page_size=query.page_size,
                total=len(lines),
            ),
        )
