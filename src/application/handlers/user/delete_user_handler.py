from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.user.delete_user_command import DeleteUserCommand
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


class DeleteUserHandler:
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

    async def handle(self, command: DeleteUserCommand):
        async with self.async_session.begin():
            user_model = await self.user_repo.find_user_by_id(id=command.user_id)
            if user_model is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="User not found!"
                )

            # Write audit log
            auditting_model = AuditingModel()
            auditting_model.user = f"{self.user.first_name} {self.user.last_name}"
            auditting_model.role = self.user.role
            auditting_model.resource = EResource.USER.value
            auditting_model.action = EAction.DELETE.value
            auditting_model.status = EAuditingStatus.SUCCESS.value

            await self.auditting_repo.create_auditing(auditting_model)

            # wipe out cache
            await self.cache_manager.wipe_out_cache(
                key=CacheKey.get_user_info_cache_key(email=user_model.email)
            )

            await self.async_session.delete(user_model)

        # print log
        setActorContext(user_id=self.user.id)
        return ApiSingletonResponse(status="success", message="Delete successfully.", data=None)
