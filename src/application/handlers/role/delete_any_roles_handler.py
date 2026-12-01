from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.role.delete_any_roles_command import DeleteAnyRolesCommand
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.infrastructure.repositories.role.role_repository import RoleRepository


class DeleteAnyRolesHandler:
    def __init__(self, async_session: AsyncSession, role_repo: RoleRepository):
        self.async_session = async_session
        self.role_repo = role_repo

    async def handle(self, command: DeleteAnyRolesCommand):
        if not bool(len(command.role_ids)):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="Please provide role ids"
            )

        async with self.async_session.begin():
            await self.role_repo.delete_any_roles_by_ids(role_ids=command.role_ids)

        return ApiSingletonResponse(
            status="success", message="Delete some roles successfully.", data=None
        )
