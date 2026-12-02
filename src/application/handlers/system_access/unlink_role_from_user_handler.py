import json

from fastapi import HTTPException, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.system_access.unlink_role_from_user_command import (
    UnlinkRoleFromUserCommand,
)
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.entities.user_entity import UserEntity
from src.domain.enums.api_entities.api_auditing_status_entity_enum import EAuditingStatus
from src.domain.enums.authorities_enum import EAction, EResource
from src.domain.enums.pub_sub_key_enum import PubSubKey
from src.domain.utils.cache.cache_key import CacheKey
from src.domain.utils.cache.redis_helper import CacheManager
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.models.auditing.auditing_model import AuditingModel
from src.infrastructure.repositories.auditting.auditting_repository import AudittingRepositoy
from src.infrastructure.repositories.user.user_repository import UserRepositoy


class UnlinkRoleFromUserHandler:
    def __init__(
        self,
        async_session: AsyncSession,
        redis: Redis,
        user: UserEntity,
        user_repo: UserRepositoy,
        cache_manager: CacheManager,
        auditting_repo: AudittingRepositoy,
    ):
        self.async_session = async_session
        self.user = user
        self.redis = redis
        self.user_repo = user_repo
        self.cache_manager = cache_manager
        self.auditting_repo = auditting_repo

    async def handle(self, command: UnlinkRoleFromUserCommand):

        async with self.async_session.begin():
            user = await self.user_repo.find_user_by_id(id=command.user_id)

            if user is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="User not found!"
                )

            user.roles.clear()
            await self.async_session.flush()

            # Write audit log
            auditting_model = AuditingModel()
            auditting_model.user = f"{self.user.first_name} {self.user.last_name}"
            auditting_model.role = self.user.role
            auditting_model.resource = EResource.USER.value
            auditting_model.action = EAction.WRITE.value
            auditting_model.status = EAuditingStatus.SUCCESS.value
            await self.auditting_repo.create_auditing(auditting_model)

        data = {
            "type": PubSubKey.USER_DELETE_ROLE,
            "message": {
                "code": user.code,
                "email": user.email,
                "message": """
                You can not access the system for further request since someone removed
                your role from system.
                """,
            },
        }

        await self.redis.publish(PubSubKey.USER_DELETE_ROLE, message=json.dumps(data))

        await self.cache_manager.wipe_out_cache(
            key=CacheKey.get_user_info_cache_key(email=user.email)
        )

        # log
        setActorContext(user_id=self.user.id)

        return ApiSingletonResponse(
            status="success", message="User has already been unlinked successfully.", data=None
        )
