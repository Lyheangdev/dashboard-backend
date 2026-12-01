from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.role.remove_permissions_from_role_command import (
    RemovePermissionsToRoleCommand,
)
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.infrastructure.repositories.permission.permission_repository import PermissionRepositoy
from src.infrastructure.repositories.role.role_repository import RoleRepository
from src.infrastructure.repositories.view.view_repository import ViewRepositoy


class RemovePermissionsFromRoleHandler:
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

    async def handle(self, command: RemovePermissionsToRoleCommand):
        async with self.async_session.begin():
            role_model = await self.role_repo.find_role_by_id(role_id=command.role_id)

            if role_model is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="Role not found!"
                )

            if len(role_model.permissions) == 0:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="No any permissions to delete!",
                )

            filter_permissions_to_delete = [
                permission
                for permission in role_model.permissions
                if permission.id in command.permission_ids
            ]

            if len(filter_permissions_to_delete) == 0:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Not matched any permission to delete!",
                )

            for permission in filter_permissions_to_delete:
                role_model.permissions.remove(permission)

            await self.async_session.flush()

        return ApiSingletonResponse(
            status="success",
            message="Permission removed from the role successfully",
            data=None,
        )
