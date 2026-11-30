from typing import Annotated

from fastapi import APIRouter, Path

from src.api.dependencies.authorization_deps import AuthorizationDeps
from src.api.dependencies.depatcher_deps import DispatcherDeps
from src.application.commands.permission.create_permission_command import CreatePermissionCommand
from src.application.commands.permission.delete_any_permissions_command import (
    DeleteAnyPermissionsCommand,
)
from src.application.commands.permission.delete_permission_command import DeletePermissionCommand
from src.application.queries.permission.get_permissions_query import GetPermissionsQuery
from src.domain.dtos.permission.permission_dtos import (
    CreatePermissionDto,
    DeletePermissionsDto,
    PermissionDto,
)
from src.domain.dtos.response_dtos import ApiCollectionResponse, ApiSingletonResponse
from src.domain.enums.authorities_enum import ERole
from src.domain.enums.endpoint_tag_enum import EApiTag
from src.infrastructure.logging.config import get_logger

logger = get_logger("Permission Resource")
router = APIRouter(prefix="/admin/permissions", tags=[EApiTag.PERMISSION])


# @! Create a permission
@router.post(
    "",
    name="Create Permission",
    response_model=ApiSingletonResponse[PermissionDto],
    dependencies=[AuthorizationDeps(roles=[ERole.SUPERADMIN])],
)
async def create_permission(
    payload: CreatePermissionDto,
    dispatcher: DispatcherDeps,
):
    return await dispatcher.handle(
        CreatePermissionCommand(resource=payload.resource, action=payload.action)
    )


# @! Get all permissions
@router.get(
    "",
    name="Get all permissions",
    response_model=ApiCollectionResponse[PermissionDto],
    dependencies=[AuthorizationDeps(roles=[ERole.SUPERADMIN])],
)
async def get_permissions(dispatcher: DispatcherDeps):
    return await dispatcher.handle(GetPermissionsQuery(page=1, page_size=50))


# @! Delete permission by its id
@router.delete(
    "/{permission_id}",
    response_model=ApiSingletonResponse[None],
    name="Delete a permission",
    dependencies=[AuthorizationDeps(roles=[ERole.SUPERADMIN])],
)
async def deletePermission(permission_id: Annotated[int, Path()], dispatcher: DispatcherDeps):
    return await dispatcher.handle(DeletePermissionCommand(permission_id=permission_id))


# @! Delete some permissions
@router.delete(
    "",
    response_model=ApiSingletonResponse[None],
    name="Delete some permissions",
    dependencies=[AuthorizationDeps(roles=[ERole.SUPERADMIN])],
)
async def deletePermissions(payload: DeletePermissionsDto, dispatcher: DispatcherDeps):
    return await dispatcher.handle(
        DeleteAnyPermissionsCommand(permission_ids=payload.permission_ids)
    )
