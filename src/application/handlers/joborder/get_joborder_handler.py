from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.queries.joborder.get_joborder_query import GetJobOrderQuery
from src.domain.dtos.joborder.joborder_dtos import JobOrderDto
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.dtos.workorder.workorder_dtos import WorkOrderDto
from src.domain.entities.user_entity import UserEntity
from src.domain.utils.cache.redis_helper import CacheManager
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.repositories.joborder.joborder_repository import JobOrderRepository


class GetJobOrderHandler:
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

    async def handle(self, query: GetJobOrderQuery):
        async with self.async_session.begin():
            joborder = await self.joborder_repo.find_one_by_id(joborder_id=query.joborder_id)

        # log
        setActorContext(user_id=self.user.id)

        return ApiSingletonResponse(
            status="success",
            message="Retrieved job order successfully.",
            data=JobOrderDto(
                id=joborder.id,
                code=joborder.code,
                workorder_id=joborder.workorder_id,
                qty=joborder.qty,
                note=joborder.note,
                created_at=joborder.created_at,
                updated_at=joborder.updated_at,
                created_by=f"{joborder.creator.first_name} {joborder.creator.last_name}",
                workorder=WorkOrderDto(
                    id=joborder.workorder.id,
                    code=joborder.workorder.code,
                    status=joborder.workorder.status,
                    note=joborder.workorder.note,
                    project_id=joborder.workorder.project_id,
                )
                if joborder is not None
                else None,
            )
            if joborder is not None
            else None,
        )
