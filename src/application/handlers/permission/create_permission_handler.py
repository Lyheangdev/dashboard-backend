from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.permission.create_permission_command import CreatePermissionCommand
from src.domain.dtos.permission.permission_dtos import PermissionDto
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.infrastructure.models.permission.permission_model import PermissionModel
from src.infrastructure.repositories.permission.permission_repository import PermissionRepositoy


class CreatePermissionHandler:
    def __init__(self, async_session: AsyncSession, repository: PermissionRepositoy):
        self.async_session = async_session
        self.repository = repository

    async def handle(self, command: CreatePermissionCommand):

        action = command.action.upper()
        resource = command.resource.upper()

        async with self.async_session.begin():
            # Look for existing permission
            exiting_permission = await self.repository.find_permission_by_resource_and_action(
                action=action, resource=resource
            )

            if exiting_permission is not None:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Can not create duplicate permission!",
                )

            permission_model = PermissionModel()
            permission_model.action = f"{action}:{resource}"
            permission_model.resource = command.resource

            permission = await self.repository.create_permission(permission_model)

        return ApiSingletonResponse(
            status="success",
            message="Create permission successfully.",
            data=PermissionDto(
                id=permission.id, resource=permission.resource, action=permission.action
            ),
        )
