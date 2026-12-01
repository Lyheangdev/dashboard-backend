from typing import Annotated

from fastapi import APIRouter, Path, Query

from src.api.dependencies.authorization_deps import AuthorizationDeps
from src.api.dependencies.depatcher_deps import DispatcherDeps
from src.application.commands.system_access.add_role_to_user_command import AddRoleToUserCommand
from src.application.commands.system_access.unlink_role_from_user_command import (
    UnlinkRoleFromUserCommand,
)
from src.application.commands.system_access.update_role_to_user_command import (
    UpdateRoleToUserCommand,
)
from src.application.queries.system_access.get_user_link_to_role_query import (
    GetUserLinkToRoleQuery,
)
from src.application.queries.system_access.get_users_link_to_role_query import (
    GetUsersLinkToRoleQuery,
)
from src.domain.dtos.response_dtos import ApiCollectionResponse, ApiSingletonResponse
from src.domain.dtos.system_access.system_access_dtos import (
    SystemAccessQueryParamsDto,
    SystemAccessUserRoleDto,
)
from src.domain.dtos.user.user_dtos import UserDto
from src.domain.enums.authorities_enum import ERole
from src.domain.enums.endpoint_tag_enum import EApiTag
from src.infrastructure.logging.config import get_logger

logger = get_logger("System Access Resource")
router = APIRouter(
    prefix="/admin/system-access",
    tags=[EApiTag.SYSTEM_ACCESS],
)


# @! Add role to a user
@router.post(
    "",
    response_model=ApiSingletonResponse[None],
    name="Add role to a user",
    dependencies=[AuthorizationDeps(roles=[ERole.SUPERADMIN])],
)
async def add_role_user(payload: SystemAccessUserRoleDto, dispatcher: DispatcherDeps):
    return await dispatcher.handle(
        AddRoleToUserCommand(user_id=payload.user_id, role_id=payload.role_id)
    )


# @! Update role for the user
@router.put(
    "",
    response_model=ApiSingletonResponse[None],
    name="Update role for the user",
    dependencies=[AuthorizationDeps(roles=[ERole.SUPERADMIN])],
)
async def update_role_user(payload: SystemAccessUserRoleDto, dispatcher: DispatcherDeps):
    return await dispatcher.handle(
        UpdateRoleToUserCommand(user_id=payload.user_id, role_id=payload.role_id)
    )


# @! Get the user that linked to the role
@router.get(
    "/user/{user_id}",
    response_model=ApiSingletonResponse[UserDto],
    name="Get the user that linked to the role",
    dependencies=[AuthorizationDeps(roles=[ERole.SUPERADMIN])],
)
async def get_user_role(user_id: Annotated[int, Path()], dispatcher: DispatcherDeps):
    return await dispatcher.handle(GetUserLinkToRoleQuery(user_id=user_id))


# @! Unlink the user from the role
@router.delete(
    "/user/{user_id}",
    response_model=ApiSingletonResponse[None],
    name="Unlink the user from the role",
    dependencies=[AuthorizationDeps(roles=[ERole.SUPERADMIN])],
)
async def unlink_user_role(user_id: Annotated[int, Path()], dispatcher: DispatcherDeps):
    return await dispatcher.handle(UnlinkRoleFromUserCommand(user_id=user_id))


# @! Get users that link to respective role
@router.get(
    "",
    response_model=ApiCollectionResponse[UserDto],
    name="Get users that link to respective role",
    dependencies=[AuthorizationDeps(roles=[ERole.SUPERADMIN])],
)
async def get_users_roles(
    query: Annotated[SystemAccessQueryParamsDto, Query()], dispatcher: DispatcherDeps
):
    return await dispatcher.handle(
        GetUsersLinkToRoleQuery(role_id=query.role_id, page=query.page, page_size=query.page_size)
    )
