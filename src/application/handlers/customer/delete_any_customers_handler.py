from fastapi import HTTPException, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.customer.delete_any_customers_command import (
    DeleteAnyCustomerCommand,
)
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.entities.user_entity import UserEntity
from src.domain.enums.authorities_enum import EAction, EResource
from src.domain.services.auditing_service import AudittingService
from src.domain.services.system_cache_service import SystemCacheService
from src.domain.utils.cache.redis_helper import CacheManager
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.repositories.customer.customer_repository import CustomerRepositoy


class DeleteAnyCustomerHandler:
    def __init__(
        self,
        async_session: AsyncSession,
        cache_manager: CacheManager,
        redis: Redis,
        audittig_service: AudittingService,
        user: UserEntity,
        customer_repo: CustomerRepositoy,
        system_cache: SystemCacheService,
    ):
        self.async_session = async_session
        self.user = user
        self.redis = redis
        self.audittig_service = audittig_service
        self.cache_manager = cache_manager
        self.customer_repo = customer_repo
        self.system_cache = system_cache

    async def handle(self, command: DeleteAnyCustomerCommand):
        async with self.async_session.begin():
            customer_models = await self.customer_repo.find_any_customeres_by_ids(
                customer_ids=command.customer_ids
            )

            if len(customer_models) == 0:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT, detail="Customers are not existed."
                )

            creator_ids = [customer.creator_id for customer in (customer_models or [])]

            # ownership check
            if not all(
                self.user.checkAuthorizedOwnership(user_id=creator_id)
                for creator_id in creator_ids
            ):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Ownership restriction, there are some others's records!.",
                )

            await self.customer_repo.delete_any_customeres_by_ids(
                customer_ids=command.customer_ids
            )

            await self.audittig_service.snapshot_auditting(
                name=self.user.full_name,
                role=self.user.role,
                resource=EResource.CUSTOMER,
                action=EAction.DELETE_ALL,
            )

        # log
        setActorContext(user_id=self.user.id)
        await self.system_cache.clear_stats_cache()

        return ApiSingletonResponse(
            status="success", message="Delete any customers successfully.", data=None
        )
