from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.queries.joborder.get_joborders_query import GetJobOrdersQuery
from src.domain.dtos.joborder.joborder_dtos import JobOrderDto
from src.domain.dtos.response_dtos import ApiCollectionResponse
from src.domain.entities.user_entity import UserEntity
from src.domain.utils.cache.redis_helper import CacheManager
from src.domain.utils.pagination_helper import calculateOffset, calculatePaginationParmas
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.repositories.joborder.joborder_repository import JobOrderRepository


class GetJobOrdersHandler:
    def __init__(
        self,
        async_session: AsyncSession,
        cache_manager: CacheManager,
        redis: Redis,
        user: UserEntity,
        joborder_repo: JobOrderRepository,
    ):
        self.async_session = async_session
        self.user = user
        self.redis = redis
        self.cache_manager = cache_manager
        self.joborder_repo = joborder_repo

    async def handle(self, query: GetJobOrdersQuery):
        async with self.async_session.begin():
            joborders = await self.joborder_repo.find_all_joborders(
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
            message="Retrieved job orders successfully.",
            data=[
                JobOrderDto(
                    id=m.id,
                    code=m.code,
                    status=m.status,
                    note=m.note,
                )
                for m in (joborders or [])
            ]
            if len(joborders) > 0
            else [],
            metadata=calculatePaginationParmas(
                page=query.page,
                page_size=query.page_size,
                total=len(joborders),
            ),
        )
