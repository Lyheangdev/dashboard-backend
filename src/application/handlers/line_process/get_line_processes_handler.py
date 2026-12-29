from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.queries.line_process.get_line_processes_query import (
    GetLineProcessesQuery,
)
from src.domain.dtos.line.line_dtos import LineDto
from src.domain.dtos.line_process.line_process_dtos import LineProcessDto
from src.domain.dtos.process.process_dtos import ProcessDto
from src.domain.dtos.response_dtos import ApiCollectionResponse
from src.domain.entities.user_entity import UserEntity
from src.domain.utils.cache.redis_helper import CacheManager
from src.domain.utils.pagination_helper import (
    calculateOffset,
    calculatePaginationParmas,
)
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.repositories.line_process.line_process_repository import (
    LineProcessRepository,
)


class GetLineProcessesHandler:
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

    async def handle(self, query: GetLineProcessesQuery):
        async with self.async_session.begin():
            line_processes = await self.line_process_repo.find_all_with_pagination(
                page=query.page,
                page_size=query.page_size,
                offset=calculateOffset(
                    page=query.page,
                    page_size=query.page_size,
                ),
            )

        # Log actor context
        setActorContext(user_id=self.user.id)

        return ApiCollectionResponse(
            status="success",
            message="Retrieved line processes successfully.",
            data=[
                LineProcessDto(
                    id=lp.id,
                    status=lp.status,
                    remark=lp.remark,
                    line=LineDto(id=lp.line.id, name=lp.line.name, note=lp.line.note)
                    if lp.line is not None
                    else None,
                    process=ProcessDto(
                        id=lp.process.id, process=lp.process.process, note=lp.process.note
                    )
                    if lp.process is not None
                    else None,
                    created_at=lp.created_at,
                    updated_at=lp.updated_at,
                    created_by=f"{lp.creator.first_name} {lp.creator.last_name}",
                )
                for lp in (line_processes or [])
            ]
            if len(line_processes) > 0
            else [],
            metadata=calculatePaginationParmas(
                page=query.page,
                page_size=query.page_size,
                total=len(line_processes),
            ),
        )
