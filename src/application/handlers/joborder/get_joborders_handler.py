from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.queries.joborder.get_joborders_query import GetJobOrdersQuery
from src.domain.dtos.joborder.joborder_dtos import JobOrderDto
from src.domain.dtos.response_dtos import ApiCollectionResponse
from src.domain.dtos.workorder.workorder_dtos import WorkOrderDto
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
            joborders = await self.joborder_repo.find_all_with_pagination(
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
                    workorder_id=m.workorder_id,
                    qty=m.qty,
                    note=m.note,
                    created_at=m.created_at,
                    updated_at=m.updated_at,
                    created_by=f"{m.creator.first_name} {m.creator.last_name}",
                    workorder=WorkOrderDto(
                        id=m.workorder.id,
                        code=m.workorder.code,
                        status=m.workorder.status,
                        note=m.workorder.note,
                        project_id=m.workorder.project_id,
                    )
                    if m.workorder is not None
                    else None,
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
