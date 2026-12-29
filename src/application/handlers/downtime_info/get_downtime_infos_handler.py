from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.queries.downtime_info.get_downtime_infos_query import GetDowntimeInfosQuery
from src.domain.dtos.downtime_info.downtime_info_dtos import DowntimeInfoDto
from src.domain.dtos.response_dtos import ApiCollectionResponse
from src.domain.entities.user_entity import UserEntity
from src.domain.utils.cache.redis_helper import CacheManager
from src.domain.utils.pagination_helper import calculateOffset, calculatePaginationParmas
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.repositories.downtime_info.donwtime_repository import (
    DowntimeInfoRepositoy,
)


class GetDowntimeInfosHandler:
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

    async def handle(self, query: GetDowntimeInfosQuery):
        async with self.async_session.begin():
            downtime_infos = await self.downtime_info_repo.find_all_with_pagination(
                page=query.page,
                page_size=query.page_size,
                offset=calculateOffset(page=query.page, page_size=query.page_size),
            )

        # log
        setActorContext(user_id=self.user.id)

        return ApiCollectionResponse(
            status="success",
            message="Retrieve downtime infos successfully.",
            data=[
                DowntimeInfoDto(
                    id=d.id,
                    code=d.code,
                    symptom=d.symptom,
                    remark=d.remark,
                    created_at=d.created_at,
                    updated_at=d.updated_at,
                    created_by=f"{d.creator.first_name} {d.creator.last_name}",
                )
                for d in (downtime_infos or [])
            ]
            if len(downtime_infos) > 0
            else [],
            metadata=calculatePaginationParmas(
                page=query.page, page_size=query.page_size, total=len(downtime_infos)
            ),
        )
