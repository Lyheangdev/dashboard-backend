from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.permission.delete_permission_command import DeletePermissionCommand
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.infrastructure.repositories.permission.permission_repository import PermissionRepositoy


class DeletePermissionHandler:
    def __init__(self, async_session: AsyncSession, repository: PermissionRepositoy):
        self.async_session = async_session
        self.repository = repository

    async def handle(self, command: DeletePermissionCommand):
        async with self.async_session.begin():
            permission = await self.repository.find_permission_by_id(
                permission_id=command.permission_id
            )

            if permission is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="Permission not found!"
                )

            await self.async_session.delete(permission)
            await self.async_session.flush()

        return ApiSingletonResponse(
            status="success",
            message="Delete permission successfully.",
            data=None,
            error=None,
        )
