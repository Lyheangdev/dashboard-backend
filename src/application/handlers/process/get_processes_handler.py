from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.queries.process.get_processes_query import GetProcessesQuery
from src.domain.dtos.process.process_dtos import ProcessDto
from src.domain.dtos.response_dtos import ApiCollectionResponse
from src.domain.entities.user_entity import UserEntity
from src.domain.utils.cache.redis_helper import CacheManager
from src.domain.utils.pagination_helper import calculateOffset, calculatePaginationParmas
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.repositories.process.process_repository import ProcessRepositoy


class GetProcessesHandler:
    def __init__(
        self,
        async_session: AsyncSession,
        cache_manager: CacheManager,
        redis: Redis,
        user: UserEntity,
        process_repo: ProcessRepositoy,
    ):
        self.async_session = async_session
        self.user = user
        self.redis = redis
        self.cache_manager = cache_manager
        self.process_repo = process_repo

    async def handle(self, query: GetProcessesQuery):
        async with self.async_session.begin():
            processes = await self.process_repo.find_all_with_pagination(
                page=query.page,
                page_size=query.page_size,
                offset=calculateOffset(page=query.page, page_size=query.page_size),
            )

        # log
        setActorContext(user_id=self.user.id)

        return ApiCollectionResponse(
            status="success",
            message="Retrieve processes successfully.",
            data=[
                ProcessDto(
                    id=p.id,
                    process=p.process,
                    note=p.note,
                    created_at=p.created_at,
                    updated_at=p.updated_at,
                    created_by=f"{p.creator.first_name} {p.creator.last_name}",
                )
                for p in (processes or [])
            ]
            if len(processes) > 0
            else [],
            metadata=calculatePaginationParmas(
                page=query.page, page_size=query.page_size, total=len(processes)
            ),
        )
