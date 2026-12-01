from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.permission.delete_any_permissions_command import (
    DeleteAnyPermissionsCommand,
)
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.infrastructure.repositories.permission.permission_repository import PermissionRepositoy


class DeleteAnyPermissionsHandler:
    def __init__(self, async_session: AsyncSession, repository: PermissionRepositoy):
        self.async_session = async_session
        self.repository = repository

    async def handle(self, command: DeleteAnyPermissionsCommand):
        async with self.async_session.begin():
            permissions = await self.repository.delete_any_permissions_by_ids(
                permission_ids=command.permission_ids
            )
            if permissions is None or len(permissions) == 0:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="Permissions not found!"
                )
            for permision in permissions:
                await self.async_session.delete(permision)

            await self.async_session.flush()

        return ApiSingletonResponse(
            status="success",
            message="Delete permissions successfully.",
            data=None,
            error=None,
        )
