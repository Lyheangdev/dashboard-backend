from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.queries.customer.get_customer_query import GetCustomerQuery
from src.domain.dtos.customer.customer_dtos import CustomerDto
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.entities.user_entity import UserEntity
from src.domain.utils.cache.redis_helper import CacheManager
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.repositories.customer.customer_repository import CustomerRepositoy


class GetCustomerHandler:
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

    async def handle(self, query: GetCustomerQuery):
        async with self.async_session.begin():
            customer = await self.customer_repo.find_one_by_id(customer_id=query.customer_id)

        # log
        setActorContext(user_id=self.user.id)

        return ApiSingletonResponse(
            status="success",
            message="Retrieved customer successfully.",
            data=CustomerDto(
                id=customer.id,
                name=customer.name,
                description=customer.description,
                created_at=customer.created_at,
                updated_at=customer.updated_at,
                created_by=f"{customer.creator.first_name} {customer.creator.last_name}",
            )
            if customer is not None
            else None,
        )
