from typing import Annotated  # noqa: I001

from fastapi import APIRouter, Path, Query

from src.api.dependencies.authorization_deps import AuthorizationDeps
from src.api.dependencies.depatcher_deps import DispatcherDeps
from src.domain.dtos.response_dtos import ApiCollectionResponse, ApiSingletonResponse
from src.domain.dtos.user.user_dtos import (
    CreateUserDto,
    DeleteUserDto,
    UpdateUserDto,
    UserDto,
    UserPaginationDto,
)
from src.domain.enums.api_entities.api_user_entity_enum import EUserStatus
from src.domain.enums.authorities_enum import ERole
from src.domain.enums.endpoint_tag_enum import EApiTag
from src.infrastructure.logging.config import get_logger

from src.application.commands.user.create_user_command import CreateUserCommmand
from src.application.commands.user.update_user_command import UpdateUserCommand
from src.application.commands.user.delete_user_command import DeleteUserCommand
from src.application.commands.user.delete_any_users_command import DeleteAnyUsersCommand
from src.application.commands.user.update_user_status_command import UpdateUserStatusCommand
from src.application.commands.user.update_user_accessibility_command import (
    UpdateUserAccessibilityCommand,
)
from src.application.queries.user.get_user_query import GetUserQuery
from src.application.queries.user.get_users_query import GetUsersQuery

logger = get_logger("User Resource")
router = APIRouter(prefix="/admin/users", tags=[EApiTag.SYSTEM_USER])


# @! Create a user
@router.post(
    "",
    response_model=ApiSingletonResponse[UserDto],
    name="Create a user",
    dependencies=[AuthorizationDeps(roles=[ERole.SUPERADMIN, ERole.ADMIN])],
)
async def create_user(payload: CreateUserDto, dispatcher: DispatcherDeps):
    return await dispatcher.handle(
        CreateUserCommmand(
            bio=payload.bio,
            code=payload.code,
            email=payload.email,
            first_name=payload.first_name,
            last_name=payload.last_name,
            password=payload.password,
        )
    )


# @! Get all users
@router.get(
    "",
    response_model=ApiCollectionResponse[UserDto],
    name="Get all users",
    dependencies=[AuthorizationDeps(roles=[ERole.SUPERADMIN, ERole.ADMIN])],
)
async def get_users(
    queryParams: Annotated[UserPaginationDto, Query()], dispatcher: DispatcherDeps
):
    return await dispatcher.handle(
        GetUsersQuery(
            page=queryParams.page,
            page_size=queryParams.page_size,
            isBanned=queryParams.isBanned,
            search=queryParams.search,
            sort_by=queryParams.sort_by,
            status=queryParams.status,
        )
    )


# @! Get a user
@router.get(
    "/{user_id}",
    response_model=ApiSingletonResponse[UserDto],
    name="Get a user",
    dependencies=[AuthorizationDeps(roles=[ERole.SUPERADMIN, ERole.ADMIN])],
)
async def get_user(user_id: Annotated[int, Path()], dispatcher: DispatcherDeps):
    return await dispatcher.handle(GetUserQuery(user_id=user_id))


# @! Update a user
@router.put(
    "/{user_id}",
    response_model=ApiSingletonResponse[UserDto],
    name="Update a user",
    dependencies=[AuthorizationDeps(roles=[ERole.SUPERADMIN, ERole.ADMIN])],
    response_model_exclude_unset=True,
)
async def update_user(
    user_id: Annotated[int, Path()], payload: UpdateUserDto, dispatcher: DispatcherDeps
):
    return await dispatcher.handle(
        UpdateUserCommand(
            user_id=user_id,
            bio=payload.bio,
            last_name=payload.last_name,
            first_name=payload.first_name,
            email=payload.email,
            code=payload.code,
            status=payload.status,
            isBanned=payload.isBanned,
        )
    )


# @! Delete a user
@router.delete(
    "/{user_id}",
    response_model=ApiSingletonResponse[UserDto],
    name="Delete a user",
    dependencies=[AuthorizationDeps(roles=[ERole.SUPERADMIN])],
)
async def delete_user(user_id: Annotated[int, Path()], dispatcher: DispatcherDeps):
    return await dispatcher.handle(DeleteUserCommand(user_id=user_id))


# @! Delete some users
@router.delete(
    "",
    response_model=ApiSingletonResponse[UserDto],
    name="Delete all/some users",
    dependencies=[AuthorizationDeps(roles=[ERole.SUPERADMIN])],
)
async def delete_users(payload: DeleteUserDto, dispatcher: DispatcherDeps):
    return await dispatcher.handle(DeleteAnyUsersCommand(user_ids=payload.user_ids))


# @! Update active / inactive mode for a user
@router.put(
    "/{user_id}/status",
    response_model=ApiSingletonResponse[None],
    dependencies=[AuthorizationDeps(roles=[ERole.SUPERADMIN])],
    name="Change to active or inactive mode for the user",
)
async def update_user_status(
    user_id: Annotated[int, Path()],
    user_status: Annotated[EUserStatus, Query()],
    dispatcher: DispatcherDeps,
):
    return await dispatcher.handle(
        UpdateUserStatusCommand(user_id=user_id, user_status=user_status)
    )


# @! Ban / Unban a user
@router.put(
    "/{user_id}/accessibility",
    response_model=ApiSingletonResponse[None],
    dependencies=[AuthorizationDeps(roles=[ERole.SUPERADMIN])],
    name="Ban or unban user",
)
async def update_user_accessibility(
    user_id: Annotated[int, Path()], isBan: Annotated[bool, Query()], dispatcher: DispatcherDeps
):
    return await dispatcher.handle(UpdateUserAccessibilityCommand(user_id=user_id, is_bann=isBan))
