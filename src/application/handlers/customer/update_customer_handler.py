from fastapi import HTTPException, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.customer.update_customer_command import UpdateCustomerCommand
from src.domain.dtos.customer.customer_dtos import UpdateCustomerDto
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.entities.user_entity import UserEntity
from src.domain.enums.authorities_enum import EAction, EResource
from src.domain.services.auditing_service import AudittingService
from src.domain.utils.cache.redis_helper import CacheManager
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.repositories.customer.customer_repository import CustomerRepositoy


class UpdateCustomerHandler:
    def __init__(
        self,
        async_session: AsyncSession,
        cache_manager: CacheManager,
        redis: Redis,
        auditting_service: AudittingService,
        user: UserEntity,
        customer_repo: CustomerRepositoy,
    ):
        self.async_session = async_session
        self.user = user
        self.redis = redis
        self.auditting_service = auditting_service
        self.cache_manager = cache_manager
        self.customer_repo = customer_repo

    async def handle(self, command: UpdateCustomerCommand):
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

            model_from_dto = UpdateCustomerDto.model_validate(command)

            filter_keys = {
                field: value
                for field, value in model_from_dto.model_dump(
                    exclude_unset=True, exclude_none=True
                ).items()
                if bool(value)
            }

            if len(filter_keys.keys()) == 0:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="There is not field to update!",
                )

            for field, value in filter_keys.items():
                setattr(customer_model, field, value)

            await self.async_session.flush()

            await self.auditting_service.snapshot_auditting(
                name=self.user.full_name,
                role=self.user.role,
                resource=EResource.CUSTOMER,
                action=EAction.UPDATE,
            )

        # log
        setActorContext(user_id=self.user.id)

        return ApiSingletonResponse(
            status="success", message="Update customer successfully.", data=None
        )
