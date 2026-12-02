from typing import Annotated

from fastapi import APIRouter, Path, Query

from src.api.dependencies.authorization_deps import AuthorizationDeps
from src.api.dependencies.depatcher_deps import DispatcherDeps
from src.application.commands.location.create_location_command import CreateLocationCommand
from src.application.commands.location.delete_any_locations_command import (
    DeleteAnyLocationsCommand,
)
from src.application.commands.location.delete_location_command import DeleteLocationCommand
from src.application.commands.location.update_location_command import UpdateLocationCommand
from src.application.queries.location.get_location_query import GetLocationQuery
from src.application.queries.location.get_locations_query import GetLocationsQuery
from src.domain.dtos.location.location_dtos import (
    CreateLocationDto,
    DeleteAnyLocationDto,
    LocationDto,
    UpdateLocationDto,
)
from src.domain.dtos.response_dtos import (
    ApiCollectionResponse,
    ApiSingletonResponse,
    BasePagination,
)
from src.domain.enums.authorities_enum import EPermission
from src.domain.enums.endpoint_tag_enum import EApiTag
from src.infrastructure.logging.config import get_logger

logger = get_logger("Location Resource")
router = APIRouter(prefix="/admin/locations", tags=[EApiTag.LOCATION])


# @! Get all locations
@router.get(
    "",
    response_model=ApiCollectionResponse[LocationDto],
    dependencies=[AuthorizationDeps(permission=EPermission.LOCATION_READ)],
    name="Get all locations",
)
async def get_all_locations(
    pageable: Annotated[BasePagination, Query()], dispatcher: DispatcherDeps
):
    return await dispatcher.handle(
        GetLocationsQuery(page=pageable.page, page_size=pageable.page_size)
    )


# @! Get location
@router.get(
    "/{location_id}",
    response_model=ApiSingletonResponse[LocationDto],
    dependencies=[AuthorizationDeps(permission=EPermission.LOCATION_READ)],
    name="Get location",
)
async def get_location(location_id: Annotated[int, Path()], dispatcher: DispatcherDeps):
    return await dispatcher.handle(GetLocationQuery(location_id=location_id))


# @! Create location
@router.post(
    "",
    response_model=ApiSingletonResponse[LocationDto],
    dependencies=[AuthorizationDeps(permission=EPermission.LOCATION_WRITE)],
    name="Create location",
)
async def create_location(payload: CreateLocationDto, dispatcher: DispatcherDeps):
    return await dispatcher.handle(
        CreateLocationCommand(location=payload.location, remark=payload.remark)
    )


# @! Update location
@router.put(
    "/{location_id}",
    response_model=ApiSingletonResponse[None],
    dependencies=[AuthorizationDeps(permission=EPermission.LOCATION_UPDATE)],
    name="Update location",
)
async def update_location(
    location_id: Annotated[int, Path()], payload: UpdateLocationDto, dispatcher: DispatcherDeps
):
    return await dispatcher.handle(
        UpdateLocationCommand(
            location_id=location_id, location=payload.location, remark=payload.remark
        )
    )


# @! Delete location
@router.delete(
    "/{location_id}",
    response_model=ApiSingletonResponse[None],
    dependencies=[AuthorizationDeps(permission=EPermission.LOCATION_DELETE)],
    name="Delete location",
)
async def delete_location(location_id: Annotated[int, Path()], dispatcher: DispatcherDeps):
    return await dispatcher.handle(DeleteLocationCommand(location_id=location_id))


# @! Delete any locations
@router.delete(
    "",
    response_model=ApiSingletonResponse[None],
    dependencies=[AuthorizationDeps(permission=EPermission.LOCATION_DELETE)],
    name="Delete any locations",
)
async def delete_any_locations(payload: DeleteAnyLocationDto, dispatcher: DispatcherDeps):
    return await dispatcher.handle(DeleteAnyLocationsCommand(location_ids=payload.location_ids))
