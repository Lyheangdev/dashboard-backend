from typing import Annotated

from fastapi import APIRouter, Path, Query

from src.api.dependencies.authorization_deps import AuthorizationDeps
from src.api.dependencies.depatcher_deps import DispatcherDeps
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
async def add_role_user(payload: SystemAccessUserRoleDto, dispatcher: DispatcherDeps): ...


# @! Update role for the user
@router.put(
    "",
    response_model=ApiSingletonResponse[None],
    name="Update role for the user",
    dependencies=[AuthorizationDeps(roles=[ERole.SUPERADMIN])],
)
async def update_role_user(payload: SystemAccessUserRoleDto, dispatcher: DispatcherDeps): ...


# @! Get the user that linked to the role
@router.get(
    "/user/{user_id}",
    response_model=ApiSingletonResponse[UserDto],
    name="Get the user that linked to the role",
    dependencies=[AuthorizationDeps(roles=[ERole.SUPERADMIN])],
)
async def get_user_role(user_id: Annotated[int, Path()], dispatcher: DispatcherDeps): ...


# @! Unlink the user from the role
@router.delete(
    "/user/{user_id}",
    response_model=ApiSingletonResponse[None],
    name="Unlink the user from the role",
    dependencies=[AuthorizationDeps(roles=[ERole.SUPERADMIN])],
)
async def unlink_user_role(user_id: Annotated[int, Path()], dispatcher: DispatcherDeps): ...


# @! Get users that link to respective role
@router.get(
    "",
    response_model=ApiCollectionResponse[UserDto],
    name="Get users that link to respective role",
    dependencies=[AuthorizationDeps(roles=[ERole.SUPERADMIN])],
)
async def get_users_roles(
    query: Annotated[SystemAccessQueryParamsDto, Query()], dispatcher: DispatcherDeps
): ...
