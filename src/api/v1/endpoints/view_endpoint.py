from typing import Annotated

from fastapi import APIRouter, Path

from src.api.dependencies.authorization_deps import AuthorizationDeps
from src.api.dependencies.depatcher_deps import DispatcherDeps
from src.application.commands.view.add_view_to_role_command import AddViewToRoleCommand
from src.application.commands.view.create_view_command import CreateViewCommand
from src.application.commands.view.delete_view_command import DeleteViewCommand
from src.application.commands.view.update_view_command import UpdateViewCommand
from src.application.queries.view.get_views_query import GetViewsQuery
from src.application.queries.view.get_views_roles_query import GetViewsRolesQuery
from src.domain.dtos.response_dtos import ApiCollectionResponse, ApiSingletonResponse
from src.domain.dtos.view.view_dtos import (
    AddOrRemoveRoleViewDto,
    CreateViewDto,
    RoleViewDto,
    UpdateViewDto,
    ViewDto,
)
from src.domain.enums.authorities_enum import ERole
from src.domain.enums.endpoint_tag_enum import EApiTag
from src.infrastructure.logging.config import get_logger

logger = get_logger("Menus Resource")
router = APIRouter(prefix="/admin/menus", tags=[EApiTag.MENU_VIEW])


# @! Get all menus
@router.get(
    "",
    response_model=ApiCollectionResponse[ViewDto],
    name="Get all menu",
    dependencies=[AuthorizationDeps(roles=[ERole.SUPERADMIN, ERole.ADMIN])],
)
async def get_all_menus(dispatcher: DispatcherDeps):
    return await dispatcher.handle(GetViewsQuery())


# @! Create a menu
@router.post(
    "",
    response_model=ApiSingletonResponse[ViewDto],
    name="Create Menu",
    dependencies=[AuthorizationDeps(roles=[ERole.SUPERADMIN])],
)
async def create_view(payload: CreateViewDto, dispatcher: DispatcherDeps):
    return await dispatcher.handle(
        CreateViewCommand(
            note=payload.note, menu=payload.menu, miscellaneous=payload.miscellaneous
        )
    )


# @! Update a menu
@router.put(
    "/{view_id}",
    response_model=ApiSingletonResponse[ViewDto],
    name="Update a view",
    dependencies=[AuthorizationDeps(roles=[ERole.SUPERADMIN])],
)
async def update_view(
    view_id: Annotated[int, Path()], payload: UpdateViewDto, dispatcher: DispatcherDeps
):
    return await dispatcher.handle(
        UpdateViewCommand(
            view_id=view_id,
            note=payload.note,
            menu=payload.menu,
            miscellaneous=payload.miscellaneous,
        )
    )


# @! Delete a menu
@router.delete(
    "{view_id}",
    response_model=ApiSingletonResponse[ViewDto],
    name="Delete a view",
    dependencies=[AuthorizationDeps(roles=[ERole.SUPERADMIN])],
)
async def deleteView(view_id: Annotated[int, Path()], dispatcher: DispatcherDeps):
    return await dispatcher.handle(DeleteViewCommand(view_id=view_id))


# @! Add menus to a role
@router.post(
    "/add-view",
    response_model=ApiSingletonResponse[None],
    name="Add menus to a role",
    dependencies=[AuthorizationDeps(roles=[ERole.SUPERADMIN, ERole.ADMIN])],
)
async def add_menus_to_role(payload: AddOrRemoveRoleViewDto, dispatcher: DispatcherDeps):
    return await dispatcher.handle(
        AddViewToRoleCommand(role_id=payload.role_id, view_ids=payload.view_ids)
    )


# @! Get roles link to the views
@router.get(
    "/roles",
    response_model=ApiCollectionResponse[RoleViewDto],
    name="Get roles link to the views",
    dependencies=[AuthorizationDeps(roles=[ERole.SUPERADMIN, ERole.ADMIN])],
)
async def get_role_menus(dispatcher: DispatcherDeps):
    return await dispatcher.handle(GetViewsRolesQuery())
