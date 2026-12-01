from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.user.update_user_accessibility_command import (
    UpdateUserAccessibilityCommand,
)
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.entities.user_entity import UserEntity
from src.domain.enums.api_entities.api_auditing_status_entity_enum import EAuditingStatus
from src.domain.enums.authorities_enum import EAction, EResource
from src.domain.utils.cache.cache_key import CacheKey
from src.domain.utils.cache.redis_helper import CacheManager
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.models.auditing.auditing_model import AuditingModel
from src.infrastructure.repositories.auditting.auditting_repository import AudittingRepositoy
from src.infrastructure.repositories.user.user_repository import UserRepositoy


class UpdateUserAccessibilityHandler:
    def __init__(
        self,
        async_session: AsyncSession,
        user: UserEntity,
        cache_manager: CacheManager,
        user_repo: UserRepositoy,
        auditting_repo: AudittingRepositoy,
    ):
        self.async_session = async_session
        self.user_repo = user_repo
        self.user = user
        self.cache_manager = cache_manager
        self.auditting_repo = auditting_repo

    async def handle(self, command: UpdateUserAccessibilityCommand):
        ban_text = "banned" if command.is_bann else "unbanned"

        async with self.async_session.begin():
            user = await self.user_repo.find_user_by_id(id=command.user_id)

            if user is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="User not found!"
                )

            if user.isBanned == command.is_bann:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"User {user.email} has alread been in {ban_text} mode!",
                )

            user_email = user.email
            user.isBanned = command.is_bann

            await self.cache_manager.wipe_out_cache(
                key=CacheKey.get_user_info_cache_key(email=user_email)
            )

            await self.async_session.flush()

            # Write audit log
            auditting_model = AuditingModel()
            auditting_model.user = f"{self.user.first_name} {self.user.last_name}"
            auditting_model.role = self.user.role
            auditting_model.resource = EResource.USER.value
            auditting_model.action = EAction.WRITE.value
            auditting_model.status = EAuditingStatus.SUCCESS.value
            await self.auditting_repo.create_auditing(auditting_model)

        setActorContext(user_id=self.user.id)

        return ApiSingletonResponse(
            status="success",
            message=f"User: {user_email} has already {ban_text} by system.",
        )
