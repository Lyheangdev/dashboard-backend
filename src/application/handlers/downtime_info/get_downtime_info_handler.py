from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.queries.downtime_info.get_downtime_info_query import GetDowntimeInfoQuery
from src.domain.dtos.downtime_info.downtime_info_dtos import DowntimeInfoDto
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.entities.user_entity import UserEntity
from src.domain.utils.cache.redis_helper import CacheManager
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.repositories.downtime_info.donwtime_repository import (
    DowntimeInfoRepositoy,
)


class GetDowtimeInfoHandler:
    def __init__(
        self,
        async_session: AsyncSession,
        cache_manager: CacheManager,
        redis: Redis,
        user: UserEntity,
        downtime_info_repo: DowntimeInfoRepositoy,
    ):
        self.async_session = async_session
        self.user = user
        self.redis = redis
        self.cache_manager = cache_manager
        self.downtime_info_repo = downtime_info_repo

    async def handle(self, query: GetDowntimeInfoQuery):
        async with self.async_session.begin():
            dt_info = await self.downtime_info_repo.find_one_by_id(
                downtime_info_id=query.downtime_info_id
            )

        # log
        setActorContext(user_id=self.user.id)

        return ApiSingletonResponse(
            status="success",
            message="Retrieved downtime info successfully.",
            data=DowntimeInfoDto(
                id=dt_info.id,
                code=dt_info.code,
                symptom=dt_info.symptom,
                remark=dt_info.remark,
                created_at=dt_info.created_at,
                updated_at=dt_info.updated_at,
                created_by=f"{dt_info.creator.first_name} {dt_info.creator.last_name}",
            )
            if dt_info is not None
            else None,
        )
