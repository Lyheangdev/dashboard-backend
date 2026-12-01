from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.process.create_process_command import CreateProcessCommand
from src.domain.dtos.permission.permission_dtos import PermissionDto
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.dtos.role.role_dtos import RoleDto
from src.domain.dtos.user.user_dtos import UserDto
from src.domain.entities.user_entity import UserEntity
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.repositories.role.role_repository import RoleRepository
from src.infrastructure.repositories.user.user_repository import UserRepositoy


class GetUserLinkToRoleHandler:
    def __init__(
        self,
        async_session: AsyncSession,
        user: UserEntity,
        user_repo: UserRepositoy,
        role_repo: RoleRepository,
    ):
        self.async_session = async_session
        self.user = user
        self.user_repo = user_repo
        self.role_repo = role_repo

    async def handle(self, command: CreateProcessCommand):
        async with self.async_session.begin():
            user = await self.user_repo.find_user_by_id(id=command.user_id)

            if user is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="User not found!"
                )

            if len(user.roles) <= 0:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="Role not found!"
                )

            role = user.roles[0]

            permission_dto = [
                PermissionDto(
                    id=permision.id, action=permision.action, resource=permision.resource
                )
                for permision in (role.permissions or [])
            ]

            role_dto = RoleDto(id=role.id, role=role.role, permissions=permission_dto)

            userDto = UserDto(
                id=user.id,
                email=user.email,
                first_name=user.first_name,
                last_name=user.last_name,
                bio=user.bio,
                asset_identifier=user.asset_identifier,
                created_at=user.created_at,
                updated_at=user.updated_at,
                role=role_dto,
            )

        setActorContext(user_id=self.user.id)

        return ApiSingletonResponse(
            status="success", message="Retrieved user and role successfully.", data=userDto
        )
