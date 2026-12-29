from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.queries.location.get_locations_query import GetLocationsQuery
from src.domain.dtos.location.location_dtos import LocationDto
from src.domain.dtos.response_dtos import ApiCollectionResponse
from src.domain.entities.user_entity import UserEntity
from src.domain.utils.cache.redis_helper import CacheManager
from src.domain.utils.pagination_helper import calculateOffset, calculatePaginationParmas
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.repositories.location.location_repository import LocationRepositoy


class GetLocationsHandler:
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

    async def handle(self, query: GetLocationsQuery):
        async with self.async_session.begin():
            locations = await self.location_repo.find_all_with_pagination(
                page=query.page,
                page_size=query.page_size,
                offset=calculateOffset(page=query.page, page_size=query.page_size),
            )

        # log
        setActorContext(user_id=self.user.id)

        return ApiCollectionResponse(
            status="success",
            message="Retrieve locations successfully.",
            data=[
                LocationDto(
                    id=m.id,
                    location=m.location,
                    remark=m.remark,
                    created_at=m.created_at,
                    updated_at=m.updated_at,
                    created_by=f"{m.creator.first_name} {m.creator.last_name}",
                )
                for m in (locations or [])
            ]
            if len(locations) > 0
            else [],
            metadata=calculatePaginationParmas(
                page=query.page, page_size=query.page_size, total=len(locations)
            ),
        )
