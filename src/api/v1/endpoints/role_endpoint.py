from typing import Annotated

from fastapi import APIRouter, Path

from src.api.dependencies.authorization_deps import AuthorizationDeps
from src.api.dependencies.depatcher_deps import DispatcherDeps
from src.application.commands.role.add_permissions_to_role_command import (
    AddPermissionsToRoleCommand,
)
from src.application.commands.role.create_role_command import CreateRoleCommand
from src.application.commands.role.delete_any_roles_command import DeleteAnyRolesCommand
from src.application.commands.role.delete_role_command import DeleteRoleCommand
from src.application.commands.role.remove_permissions_from_role_command import (
    RemovePermissionsToRoleCommand,
)
from src.application.commands.role.update_role_command import UpdateRoleCommand
from src.application.queries.role.get_role_query import GetRoleQuery
from src.application.queries.role.get_roles_query import GetRolesQuery
from src.application.queries.role.get_roles_users_query import GetRolesUsersQuery
from src.domain.dtos.response_dtos import ApiCollectionResponse, ApiSingletonResponse
from src.domain.dtos.role.role_dtos import (
    ConfigUsersRolesDto,
    CreateRoleDto,
    DeleteRolesDto,
    RoleDto,
    RolePermissionsDot,
    UpdateRoleDto,
)
from src.domain.enums.authorities_enum import ERole
from src.domain.enums.endpoint_tag_enum import EApiTag
from src.infrastructure.logging.config import get_logger

logger = get_logger("Role Resource")
router = APIRouter(prefix="/admin/roles", tags=[EApiTag.ROLE])


# @! Create a role
@router.post(
    "",
    response_model=ApiSingletonResponse[None],
    name="Create role",
    description="Key Note: ***permission_ids*** is the optional field.",
    dependencies=[AuthorizationDeps(roles=[ERole.SUPERADMIN])],
)
async def create_role(payload: CreateRoleDto, dispatcher: DispatcherDeps):
    return await dispatcher.handle(
        CreateRoleCommand(
            role=payload.role,
            remark=payload.remark,
            menus_ids=payload.menus_ids,
            permission_ids=payload.permission_ids,
        )
    )


# @! Update a role
@router.put(
    "/{role_id}",
    response_model=ApiSingletonResponse[None],
    name="Update a role",
    dependencies=[AuthorizationDeps(roles=[ERole.SUPERADMIN])],
)
async def update_role(
    role_id: Annotated[int, Path()], payload: UpdateRoleDto, dispatcher: DispatcherDeps
):
    return await dispatcher.handle(
        UpdateRoleCommand(
            role_id=role_id,
            role=payload.role,
            remark=payload.remark,
            menus_ids=payload.view_ids,
            permission_ids=payload.permission_ids,
        )
    )


# @! Remove permissions from a role
@router.delete(
    "/{role_id}/permission",
    response_model=ApiSingletonResponse[None],
    name="Remove permissions from a role",
    dependencies=[AuthorizationDeps(roles=[ERole.SUPERADMIN])],
)
async def remove_permissions_from_role(
    role_id: Annotated[int, Path()], payload: RolePermissionsDot, dispatcher: DispatcherDeps
):
    return await dispatcher.handle(
        RemovePermissionsToRoleCommand(role_id=role_id, permission_ids=payload.permission_ids)
    )


# @! Get user & role data
@router.get(
    "/config",
    response_model=ApiSingletonResponse[ConfigUsersRolesDto],
    name="Get users and roles",
    dependencies=[AuthorizationDeps(roles=[ERole.SUPERADMIN])],
)
async def get_user_role(dispatcher: DispatcherDeps):
    return await dispatcher.handle(GetRolesUsersQuery())


# @! Get role by id
@router.get(
    "/{role_id}",
    response_model=ApiSingletonResponse[RoleDto],
    name="Get a role",
    dependencies=[AuthorizationDeps(roles=[ERole.SUPERADMIN])],
)
async def get_role(role_id: Annotated[int, Path()], dispatcher: DispatcherDeps):
    return await dispatcher.handle(GetRoleQuery(role_id=role_id))


# @! Get roles
@router.get(
    "",
    response_model=ApiCollectionResponse[RoleDto],
    name="Get roles",
    dependencies=[AuthorizationDeps(roles=[ERole.SUPERADMIN])],
)
async def get_roles(dispatcher: DispatcherDeps):
    return await dispatcher.handle(GetRolesQuery(page=1, page_size=100))


# @! Add some permisions to a role
@router.post(
    "/{role_id}/permission",
    response_model=ApiSingletonResponse[RoleDto],
    name="Add permissions to a role",
    dependencies=[AuthorizationDeps(roles=[ERole.SUPERADMIN])],
)
async def addRolePermission(
    role_id: Annotated[int, Path()], payload: RolePermissionsDot, dispatcher: DispatcherDeps
):
    return await dispatcher.handle(
        AddPermissionsToRoleCommand(role_id=role_id, permission_ids=payload.permission_ids)
    )


# @! Delete a role
@router.delete(
    "/{role_id}",
    response_model=ApiSingletonResponse[None],
    name="Delete a role",
    dependencies=[AuthorizationDeps(roles=[ERole.SUPERADMIN])],
)
async def deleteRole(role_id: Annotated[int, Path()], dispatcher: DispatcherDeps):
    return await dispatcher.handle(DeleteRoleCommand(role_id=role_id))


# @! Delete some roles by its ids
@router.delete(
    "",
    response_model=ApiSingletonResponse[None],
    name="Delete some roles by its ids",
    dependencies=[AuthorizationDeps(roles=[ERole.SUPERADMIN])],
)
async def deleteRoles(payload: DeleteRolesDto, dispatcher: DispatcherDeps):
    return await dispatcher.handle(DeleteAnyRolesCommand(role_ids=payload.role_ids))
