from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.queries.workorder.get_workorder_query import GetWorkorderQuery
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.dtos.workorder.workorder_dtos import WorkOrderDto
from src.domain.entities.user_entity import UserEntity
from src.domain.utils.cache.redis_helper import CacheManager
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.repositories.workorder.workorder_repository import WorkOrderRepository


class GetWorkorderHandler:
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

    async def handle(self, query: GetWorkorderQuery):
        async with self.async_session.begin():
            workorder = await self.workorder_repo.find_one_by_id(workorder_id=query.workorder_id)

        # Log actor context
        setActorContext(user_id=self.user.id)

        return ApiSingletonResponse(
            status="success",
            message="Retrieved workorder successfully.",
            data=WorkOrderDto(
                id=workorder.id,
                project_id=workorder.project_id,
                code=workorder.code,
                qty=workorder.qty,
                status=workorder.status,
                note=workorder.note,
                created_at=workorder.created_at,
                updated_at=workorder.updated_at,
                created_by=f"{workorder.creator.first_name} {workorder.creator.last_name}",
            )
            if workorder is not None
            else None,
        )
