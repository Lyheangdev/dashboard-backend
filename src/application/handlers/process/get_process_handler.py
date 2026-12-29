from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.queries.process.get_process_query import GetProcessQuery
from src.domain.dtos.process.process_dtos import ProcessDto
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.entities.user_entity import UserEntity
from src.domain.utils.cache.redis_helper import CacheManager
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.repositories.process.process_repository import ProcessRepositoy


class GetProcessHandler:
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

    async def handle(self, query: GetProcessQuery):
        async with self.async_session.begin():
            process = await self.process_repo.find_one_by_id(process_id=query.process_id)

        # log
        setActorContext(user_id=self.user.id)

        return ApiSingletonResponse(
            status="success",
            message="Retrieved process successfully.",
            data=ProcessDto(
                id=process.id,
                process=process.process,
                note=process.note,
                created_at=process.created_at,
                updated_at=process.updated_at,
                created_by=f"{process.creator.first_name} {process.creator.last_name}",
            )
            if process is not None
            else None,
        )
