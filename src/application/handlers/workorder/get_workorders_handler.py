from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.queries.workorder.get_workorders_query import GetWorkordersQuery
from src.domain.dtos.response_dtos import ApiCollectionResponse
from src.domain.dtos.workorder.workorder_dtos import WorkOrderDto
from src.domain.entities.user_entity import UserEntity
from src.domain.utils.cache.redis_helper import CacheManager
from src.domain.utils.pagination_helper import calculateOffset, calculatePaginationParmas
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.repositories.workorder.workorder_repository import WorkOrderRepository


class GetWorkordersHandler:
    def __init__(
        self,
        async_session: AsyncSession,
        cache_manager: CacheManager,
        redis: Redis,
        user: UserEntity,
        workorder_repo: WorkOrderRepository,
    ):
        self.async_session = async_session
        self.user = user
        self.redis = redis
        self.cache_manager = cache_manager
        self.workorder_repo = workorder_repo

    async def handle(self, query: GetWorkordersQuery):
        async with self.async_session.begin():
            workorders = await self.workorder_repo.find_all_with_pagination(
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
            message="Retrieved workorders successfully.",
            data=[
                WorkOrderDto(
                    id=w.id,
                    project_id=w.project_id,
                    code=w.code,
                    status=w.status,
                    qty=w.qty,
                    note=w.note,
                    created_at=w.created_at,
                    updated_at=w.updated_at,
                    created_by=f"{w.creator.first_name} {w.creator.last_name}",
                )
                for w in (workorders or [])
            ]
            if len(workorders) > 0
            else [],
            metadata=calculatePaginationParmas(
                page=query.page,
                page_size=query.page_size,
                total=len(workorders),
            ),
        )
