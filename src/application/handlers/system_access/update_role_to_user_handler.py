from fastapi import HTTPException, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.system_access.update_role_to_user_command import (
    UpdateRoleToUserCommand,
)
from src.domain.dtos.pub_sub_dtos import SSEEventBroker
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.dtos.user.user_dtos import BaseUserDto
from src.domain.entities.user_entity import UserEntity
from src.domain.enums.api_entities.api_auditing_status_entity_enum import EAuditingStatus
from src.domain.enums.authorities_enum import EAction, EResource
from src.domain.enums.pub_sub_key_enum import PubSubKey
from src.domain.utils.cache.cache_key import CacheKey
from src.domain.utils.cache.redis_helper import CacheManager
from src.domain.utils.publish_helper import publish_event
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.models.auditing.auditing_model import AuditingModel
from src.infrastructure.repositories.auditting.auditting_repository import AudittingRepositoy
from src.infrastructure.repositories.role.role_repository import RoleRepository
from src.infrastructure.repositories.user.user_repository import UserRepositoy


class UpdateRoleToUserHandler:
    def __init__(
        self,
        async_session: AsyncSession,
        user: UserEntity,
        cache_manager: CacheManager,
        redis: Redis,
        user_repo: UserRepositoy,
        role_repo: RoleRepository,
        auditting_repo: AudittingRepositoy,
    ):
        self.async_session = async_session
        self.user = user
        self.redis = redis
        self.cache_manager = cache_manager
        self.user_repo = user_repo
        self.role_repo = role_repo
        self.auditting_repo = auditting_repo

    async def handle(self, command: UpdateRoleToUserCommand):
        async with self.async_session.begin():
            user = await self.user_repo.find_user_by_id(id=command.user_id)

            if user is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="User not found!"
                )

            if len(user.roles) > 0:
                is_matched_role = any(role.id == command.role_id for role in user.roles)
                if is_matched_role:
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT, detail="Role is already in used!"
                    )
                user.roles.clear()

            # Lookup roles to add
            role = await self.role_repo.find_role_by_id(role_id=command.role_id)

            if role is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="Role is not found!"
                )

            # --- Publish to redis and send to frontend through SSE event
            await publish_event(
                channel=PubSubKey.USER_UPDATE_ROLE,
                redis=self.redis,
                schema=SSEEventBroker(
                    event=PubSubKey.USER_DELETE_ROLE,
                    message=BaseUserDto(
                        first_name=user.first_name,
                        last_name=user.last_name,
                        email=user.email,
                        code=user.code,
                        bio=user.bio,
                    ),
                ),
            )

            await self.cache_manager.wipe_out_cache(
                key=CacheKey.get_user_info_cache_key(email=user.email)
            )

            # Attach current role for current user
            user.roles.append(role)
            await self.async_session.flush()

            # Write audit log
            auditting_model = AuditingModel()
            auditting_model.user = f"{self.user.first_name} {self.user.last_name}"
            auditting_model.role = self.user.role
            auditting_model.resource = EResource.USER.value
            auditting_model.action = EAction.WRITE.value
            auditting_model.status = EAuditingStatus.SUCCESS.value
            await self.auditting_repo.create_auditing(auditting_model)

        # log
        setActorContext(user_id=self.user.id)

        return ApiSingletonResponse(
            status="success",
            message=f"User {user.email} has been updated to role {role.role} successfully.",
            data=None,
        )
