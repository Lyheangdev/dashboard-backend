from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.queries.customer.get_customers_query import GetCustomersQuery
from src.domain.dtos.customer.customer_dtos import CustomerDto
from src.domain.dtos.response_dtos import ApiCollectionResponse
from src.domain.entities.user_entity import UserEntity
from src.domain.utils.cache.redis_helper import CacheManager
from src.domain.utils.pagination_helper import calculateOffset, calculatePaginationParmas
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.repositories.customer.customer_repository import CustomerRepositoy


class GetCustomersHandler:
    def __init__(
        self,
        async_session: AsyncSession,
        cache_manager: CacheManager,
        redis: Redis,
        user: UserEntity,
        customer_repo: CustomerRepositoy,
    ):
        self.async_session = async_session
        self.user = user
        self.redis = redis
        self.cache_manager = cache_manager
        self.customer_repo = customer_repo

    async def handle(self, query: GetCustomersQuery):
        async with self.async_session.begin():
            customers = await self.customer_repo.find_all_with_pagination(
                page=query.page,
                page_size=query.page_size,
                offset=calculateOffset(page=query.page, page_size=query.page_size),
            )

        # log
        setActorContext(user_id=self.user.id)

        return ApiCollectionResponse(
            status="success",
            message="Retrieve customers successfully.",
            data=[
                CustomerDto(
                    id=c.id,
                    name=c.name,
                    description=c.description,
                    created_at=c.created_at,
                    updated_at=c.updated_at,
                    created_by=f"{c.creator.first_name} {c.creator.last_name}",
                )
                for c in (customers or [])
            ]
            if len(customers) > 0
            else [],
            metadata=calculatePaginationParmas(
                page=query.page, page_size=query.page_size, total=len(customers)
            ),
        )
