from fastapi import HTTPException, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.customer.create_customer_command import CreateCustomerCommand
from src.domain.dtos.customer.customer_dtos import CustomerDto
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.entities.user_entity import UserEntity
from src.domain.enums.authorities_enum import EAction, EResource
from src.domain.services.auditing_service import AudittingService
from src.domain.services.system_cache_service import SystemCacheService
from src.domain.utils.cache.redis_helper import CacheManager
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.models.customer.customer_model import CustomerModel
from src.infrastructure.repositories.customer.customer_repository import CustomerRepositoy


class CreateCustomerHandler:
    def __init__(
        self,
        async_session: AsyncSession,
        cache_manager: CacheManager,
        redis: Redis,
        user: UserEntity,
        auditting_service: AudittingService,
        customer_repo: CustomerRepositoy,
        system_cache: SystemCacheService,
    ):
        self.async_session = async_session
        self.user = user
        self.redis = redis
        self.auditting_service = auditting_service
        self.cache_manager = cache_manager
        self.customer_repo = customer_repo
        self.customer_repo = customer_repo
        self.system_cache = system_cache

    async def handle(self, command: CreateCustomerCommand):
        async with self.async_session.begin():
            customer = await self.customer_repo.find_customer_by_name(name=command.name)

            if customer is not None:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT, detail="Customer is already existed."
                )

            customer_model = CustomerModel()
            customer_model.name = command.name
            customer_model.description = command.description
            customer_model.creator_id = self.user.id

            result = await self.customer_repo.create_customer(model=customer_model)

            await self.auditting_service.snapshot_auditting(
                name=self.user.full_name,
                role=self.user.role,
                resource=EResource.CUSTOMER,
                action=EAction.WRITE,
            )

        # log
        setActorContext(user_id=self.user.id)
        await self.system_cache.clear_stats_cache()

        return ApiSingletonResponse(
            status="success",
            message="Create customer successfully.",
            data=CustomerDto(id=result.id, name=result.name, description=result.description)
            if result is not None
            else None,
        )
