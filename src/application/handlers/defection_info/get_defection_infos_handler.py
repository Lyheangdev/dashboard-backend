from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.queries.defection_info.get_defection_infos_query import (
    GetDefectionInfosQuery,
)
from src.domain.dtos.defection_info.defection_info_dtos import DefectionInfoDto
from src.domain.dtos.response_dtos import ApiCollectionResponse
from src.domain.entities.user_entity import UserEntity
from src.domain.utils.cache.redis_helper import CacheManager
from src.domain.utils.pagination_helper import calculateOffset, calculatePaginationParmas
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.repositories.defection_info.defection_info_repository import (
    DefectionInfoRepositoy,
)


class GetDefectionInfosHandler:
    def __init__(
        self,
        async_session: AsyncSession,
        cache_manager: CacheManager,
        redis: Redis,
        user: UserEntity,
        defection_info_repo: DefectionInfoRepositoy,
    ):
        self.async_session = async_session
        self.user = user
        self.redis = redis
        self.cache_manager = cache_manager
        self.defection_info_repo = defection_info_repo

    async def handle(self, query: GetDefectionInfosQuery):
        async with self.async_session.begin():
            defection_infos = await self.defection_info_repo.find_all_with_pagination(
                page=query.page,
                page_size=query.page_size,
                offset=calculateOffset(page=query.page, page_size=query.page_size),
            )

        # log
        setActorContext(user_id=self.user.id)

        return ApiCollectionResponse(
            status="success",
            message="Retrieve defection infos successfully.",
            data=[
                DefectionInfoDto(
                    id=d.id,
                    mode=d.mode,
                    note=d.note,
                    created_at=d.created_at,
                    updated_at=d.updated_at,
                    created_by=f"{d.creator.first_name} {d.creator.last_name}",
                )
                for d in (defection_infos or [])
            ]
            if len(defection_infos) > 0
            else [],
            metadata=calculatePaginationParmas(
                page=query.page, page_size=query.page_size, total=len(defection_infos)
            ),
        )
