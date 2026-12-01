from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.role.delete_role_command import DeleteRoleCommand
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.infrastructure.repositories.permission.permission_repository import PermissionRepositoy
from src.infrastructure.repositories.role.role_repository import RoleRepository
from src.infrastructure.repositories.view.view_repository import ViewRepositoy


class DeleteRoleHandler:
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

    async def handle(self, command: DeleteRoleCommand):
        async with self.async_session.begin():
            role_model = await self.role_repo.find_role_by_id(role_id=command.role_id)

            if role_model is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="Role not found!"
                )

            await self.async_session.delete(role_model)
            await self.async_session.flush()

        return ApiSingletonResponse(
            status="success", message="Delete role successfully.", data=None
        )
