from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.queries.defection_info.get_defection_info_query import GetDefectionInfoQuery
from src.domain.dtos.defection_info.defection_info_dtos import DefectionInfoDto
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.entities.user_entity import UserEntity
from src.domain.utils.cache.redis_helper import CacheManager
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.repositories.defection_info.defection_info_repository import (
    DefectionInfoRepositoy,
)


class GetDefectionInfoHandler:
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

    async def handle(self, query: GetDefectionInfoQuery):
        async with self.async_session.begin():
            df_info = await self.defection_info_repo.find_one_by_id(
                defection_info_id=query.defection_info_id
            )

        # log
        setActorContext(user_id=self.user.id)

        return ApiSingletonResponse(
            status="success",
            message="Retrieved defection info successfully.",
            data=DefectionInfoDto(
                id=df_info.id,
                mode=df_info.mode,
                note=df_info.note,
                created_at=df_info.created_at,
                updated_at=df_info.updated_at,
                created_by=f"{df_info.creator.first_name} {df_info.creator.last_name}",
            )
            if df_info is not None
            else None,
        )
