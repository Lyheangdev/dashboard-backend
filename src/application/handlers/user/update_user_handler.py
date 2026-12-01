from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.user.update_user_command import UpdateUserCommand
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.dtos.user.user_dtos import UpdateUserDto, UserDto
from src.domain.entities.user_entity import UserEntity
from src.domain.enums.api_entities.api_auditing_status_entity_enum import EAuditingStatus
from src.domain.enums.authorities_enum import EAction, EResource
from src.domain.utils.cache.cache_key import CacheKey
from src.domain.utils.cache.redis_helper import CacheManager
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.models.auditing.auditing_model import AuditingModel
from src.infrastructure.repositories.auditting.auditting_repository import AudittingRepositoy
from src.infrastructure.repositories.user.user_repository import UserRepositoy


class UpdateUserHandler:
    def __init__(
        self,
        async_session: AsyncSession,
        user: UserEntity,
        cache_manager: CacheManager,
        user_repo: UserRepositoy,
        auditting_rep: AudittingRepositoy,
    ):
        self.async_session = async_session
        self.user_repo = user_repo
        self.cache_manager = cache_manager
        self.auditting_repo = auditting_rep
        self.user = user

    async def handle(self, command: UpdateUserCommand):
        async with self.async_session.begin():
            user_model = await self.user_repo.find_user_by_id(id=command.user_id)

            if user_model is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="User not found !"
                )

            dto = UpdateUserDto(
                status=command.status,
                isBanned=command.isBanned,
                code=command.code,
                bio=command.bio,
                email=command.email,
                last_name=command.last_name,
                first_name=command.first_name,
            )

            filter_keys = {
                field: value
                for field, value in dto.model_dump(exclude_unset=True, exclude_none=True).items()
                if value != ""
            }

            if len(filter_keys.keys()) == 0:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST, detail="No updated data!"
                )

            for field, value in filter_keys.items():
                setattr(user_model, field, value)

            await self.cache_manager.wipe_out_cache(
                key=CacheKey.get_user_info_cache_key(email=user_model.email)
            )

            await self.async_session.flush()

            # Write audit log
            auditting_model = AuditingModel()
            auditting_model.user = f"{self.user.first_name} {self.user.last_name}"
            auditting_model.role = self.user.role
            auditting_model.resource = EResource.USER.value
            auditting_model.action = EAction.UPDATE.value
            auditting_model.status = EAuditingStatus.SUCCESS.value

            await self.auditting_repo.create_auditing(auditting_model)

        # log
        setActorContext(user_id=self.user.id)

        return ApiSingletonResponse(
            status="success",
            message="Update user successfully.",
            data=UserDto(
                id=user_model.id,
                first_name=user_model.first_name,
                last_name=user_model.last_name,
                code=user_model.code,
                status=user_model.status,
                isBanned=user_model.isBanned,
                bio=user_model.bio,
                asset_identifier=user_model.asset_identifier,
                email=user_model.email,
                created_at=user_model.created_at,
                updated_at=user_model.updated_at,
            ),
        )
