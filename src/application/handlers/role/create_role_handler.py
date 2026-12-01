from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.role.create_role_command import CreateRoleCommand
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.infrastructure.models.role.role_model import RoleModel
from src.infrastructure.repositories.permission.permission_repository import PermissionRepositoy
from src.infrastructure.repositories.role.role_repository import RoleRepository
from src.infrastructure.repositories.view.view_repository import ViewRepositoy


class CreateRoleHandler:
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

    async def handle(self, command: CreateRoleCommand):
        role = command.role.capitalize()
        remark = command.remark
        permission_ids = command.permission_ids
        menu_ids = command.menus_ids

        async with self.async_session.begin():
            role_model = RoleModel()
            role_model.role = role
            role_model.remark = remark

            role_result = await self.role_repo.find_role_by_name(role=role)

            # Check duplicate role
            if role_result is not None:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Can not create duplicate role!",
                )

            if permission_ids is not None and len(permission_ids) > 0:
                permissions_result = await self.permision_repo.find_any_permissions_by_ids(
                    permission_ids=permission_ids
                )

                # Add permissons only if permissions_result exist
                if len(permissions_result) > 0:
                    role_model.permissions.extend(permissions_result)

            if menu_ids is not None and len(menu_ids) > 0:
                menus_result = await self.view_repo.find_any_views_by_ids(view_ids=menu_ids)

                # Add views only if menus_result exist
                if len(menus_result) > 0:
                    role_model.views.extend(menus_result)

            await self.role_repo.create_role(role_model)

        return ApiSingletonResponse(
            status="success",
            message="Create role successfully.",
            data=None,
        )
