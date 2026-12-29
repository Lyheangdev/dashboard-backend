from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.queries.location.get_location_query import GetLocationQuery
from src.domain.dtos.location.location_dtos import LocationDto
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.entities.user_entity import UserEntity
from src.domain.utils.cache.redis_helper import CacheManager
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.repositories.location.location_repository import LocationRepositoy


class GetLocationHandler:
    def __init__(
        self,
        async_session: AsyncSession,
        cache_manager: CacheManager,
        redis: Redis,
        user: UserEntity,
        location_repo: LocationRepositoy,
    ):
        self.async_session = async_session
        self.user = user
        self.redis = redis
        self.cache_manager = cache_manager
        self.location_repo = location_repo

    async def handle(self, query: GetLocationQuery):
        async with self.async_session.begin():
            location = await self.location_repo.find_one_by_id(location_id=query.location_id)

        # log
        setActorContext(user_id=self.user.id)

        return ApiSingletonResponse(
            status="success",
            message="Retrieved location successfully.",
            data=LocationDto(
                id=location.id,
                location=location.location,
                remark=location.remark,
                created_at=location.created_at,
                updated_at=location.updated_at,
                created_by=f"{location.creator.first_name} {location.creator.last_name}",
            )
            if location is not None
            else None,
        )
