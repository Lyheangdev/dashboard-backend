from fastapi import HTTPException, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.customer.delete_customer_command import DeleteCustomerCommand
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.entities.user_entity import UserEntity
from src.domain.enums.authorities_enum import EAction, EResource
from src.domain.services.auditing_service import AudittingService
from src.domain.services.system_cache_service import SystemCacheService
from src.domain.utils.cache.redis_helper import CacheManager
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.repositories.customer.customer_repository import CustomerRepositoy


class DeleteCustomerHandler:
    def __init__(
        self,
        async_session: AsyncSession,
        cache_manager: CacheManager,
        redis: Redis,
        auditting_service: AudittingService,
        user: UserEntity,
        customer_repo: CustomerRepositoy,
        system_cache: SystemCacheService,
    ):
        self.async_session = async_session
        self.user = user
        self.redis = redis
        self.auditting_service = auditting_service
        self.cache_manager = cache_manager
        self.customer_repo = customer_repo
        self.system_cache = system_cache

    async def handle(self, command: DeleteCustomerCommand):
        async with self.async_session.begin():
            customer_model = await self.customer_repo.find_customer_by_id(
                customer_id=command.customer_id
            )

            if customer_model is None:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT, detail="Customer is not existed."
                )

            # ownership check
            if not self.user.checkAuthorizedOwnership(user_id=customer_model.creator_id):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Ownership restriction, you can not update others's record!.",
                )

            await self.customer_repo.delete_customer_by_id(customer_id=command.customer_id)
            await self.auditting_service.snapshot_auditting(
                name=self.user.first_name,
                role=self.user.role,
                resource=EResource.CUSTOMER,
                action=EAction.DELETE,
            )

        # log
        setActorContext(user_id=self.user.id)
        await self.system_cache.clear_stats_cache()

        return ApiSingletonResponse(
            status="success", message="Delete customer successfully.", data=None
        )
