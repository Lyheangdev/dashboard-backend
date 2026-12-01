from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.system_access.add_role_to_user_command import AddRoleToUserCommand
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.entities.user_entity import UserEntity
from src.domain.enums.api_entities.api_auditing_status_entity_enum import EAuditingStatus
from src.domain.enums.authorities_enum import EAction, EResource
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.models.auditing.auditing_model import AuditingModel
from src.infrastructure.repositories.auditting.auditting_repository import AudittingRepositoy
from src.infrastructure.repositories.role.role_repository import RoleRepository
from src.infrastructure.repositories.user.user_repository import UserRepositoy


class AddRoleToUserHandler:
    def __init__(
        self,
        async_session: AsyncSession,
        user: UserEntity,
        user_repo: UserRepositoy,
        role_repo: RoleRepository,
        auditting_repo: AudittingRepositoy,
    ):
        self.async_session = async_session
        self.user = user
        self.user_repo = user_repo
        self.role_repo = role_repo
        self.auditting_repo = auditting_repo

    async def handle(self, command: AddRoleToUserCommand):

        async with self.async_session.begin():
            user = await self.user_repo.find_user_by_id(id=command.user_id)

            if user is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="User not found!"
                )

            role = await self.role_repo.find_role_by_id(role_id=command.role_id)

            if role is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="Role not found!"
                )

            if len(user.roles) > 0:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT, detail="Can not link duplicate user!"
                )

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

        # print log
        setActorContext(user_id=self.user.id)

        return ApiSingletonResponse(
            status="success",
            message=f"User {user.email} linked to role {role.role} successfully.",
            data=None,
        )
