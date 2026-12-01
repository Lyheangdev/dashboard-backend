from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.role.update_role_command import UpdateRoleCommand
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.infrastructure.repositories.permission.permission_repository import PermissionRepositoy
from src.infrastructure.repositories.role.role_repository import RoleRepository
from src.infrastructure.repositories.view.view_repository import ViewRepositoy


class UpdateRoleHandler:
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

    async def handle(self, command: UpdateRoleCommand):
        role_id = command.role_id
        role = command.role
        remark = command.remark
        menu_ids = command.menus_ids
        permission_ids = command.permission_ids

        async with self.async_session.begin():
            role_model = await self.role_repo.find_role_by_id(role_id=role_id)

            if role_model is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="Role not found!"
                )

            menus_result = await self.view_repo.find_any_views_by_ids(view_ids=menu_ids)

            if len(menus_result) >= 0:
                role_model.views.clear()
                role_model.views.extend(menus_result)

            permissions_result = await self.permision_repo.find_any_permissions_by_ids(
                permission_ids=permission_ids
            )

            if len(permissions_result) >= 0:
                role_model.permissions.clear()
                role_model.permissions.extend(permissions_result)

            # Check whether alter only role name
            if role is not None:
                role_model.role = role.capitalize()

            if remark is not None:
                role_model.remark = remark

            await self.async_session.flush()

        return ApiSingletonResponse(
            status="success",
            message="Update role successfully",
            data=None,
        )
