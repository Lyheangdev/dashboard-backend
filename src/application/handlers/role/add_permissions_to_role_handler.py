from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.role.add_permissions_to_role_command import (
    AddPermissionsToRoleCommand,
)
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.infrastructure.repositories.permission.permission_repository import PermissionRepositoy
from src.infrastructure.repositories.role.role_repository import RoleRepository
from src.infrastructure.repositories.view.view_repository import ViewRepositoy


class AddPermissionsToRoleHandler:
    def __init__(
        self,
        async_session: AsyncSession,
        role_repo: RoleRepository,
        permision_repo: PermissionRepositoy,
        view_repo: ViewRepositoy,
    ):
        self.async_session = async_session
        self.role_repo = role_repo
        self.permision_repo = permision_repo
        self.view_repo = view_repo

    async def handle(self, command: AddPermissionsToRoleCommand):
        async with self.async_session.begin():
            role_model = await self.role_repo.find_role_by_id(role_id=command.role_id)

            if role_model is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="Role not found!"
                )

            # Check if permissions are duplicate
            is_duplicate = any(
                permission.id in command.permission_ids for permission in role_model.permissions
            )

            if is_duplicate:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Can not add duplicate permission!",
                )

            permissions_result = await self.permision_repo.find_any_permissions_by_ids(
                permission_ids=command.permission_ids
            )

            if len(permissions_result) == 0:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="You ar trying to add non-existing permission!",
                )

            for permission in permissions_result:
                role_model.permissions.append(permission)

            await self.async_session.flush()

        return ApiSingletonResponse(
            status="success", message="Add some permissions successfully", data=None
        )
