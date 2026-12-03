from typing import Annotated

from fastapi import APIRouter, Path, Query

from src.api.dependencies.authorization_deps import AuthorizationDeps
from src.api.dependencies.depatcher_deps import DispatcherDeps
from src.application.commands.line.create_line_command import CreateLineCommand
from src.application.commands.line.delete_any_lines_command import (
    DeleteAnyLinesCommand,
)
from src.application.commands.line.delete_line_command import DeleteLineCommand
from src.application.commands.line.update_line_command import UpdateLineCommand
from src.application.queries.line.get_line_query import GetLineQuery
from src.application.queries.line.get_lines_query import GetLinesQuery
from src.domain.dtos.line.line_dtos import (
    CreateLineDto,
    DeleteAnyLineDto,
    LineDto,
    UpdateLineDto,
)
from src.domain.dtos.response_dtos import (
    ApiCollectionResponse,
    ApiSingletonResponse,
    BasePagination,
)
from src.domain.enums.authorities_enum import EPermission
from src.domain.enums.endpoint_tag_enum import EApiTag
from src.infrastructure.logging.config import get_logger

logger = get_logger("Line Resource")
router = APIRouter(prefix="/admin/lines", tags=[EApiTag.LINE])


# @! Get all lines
@router.get(
    "",
    response_model=ApiCollectionResponse[LineDto],
    dependencies=[AuthorizationDeps(permission=EPermission.LINE_READ)],
    name="Get all lines",
)
async def get_all_lines(
    pageable: Annotated[BasePagination, Query()],
    dispatcher: DispatcherDeps,
):
    return await dispatcher.handle(
        GetLinesQuery(page=pageable.page, page_size=pageable.page_size)
    )


# @! Get line
@router.get(
    "/{line_id}",
    response_model=ApiSingletonResponse[LineDto],
    dependencies=[AuthorizationDeps(permission=EPermission.LINE_READ)],
    name="Get line",
)
async def get_line(
    line_id: Annotated[int, Path()],
    dispatcher: DispatcherDeps,
):
    return await dispatcher.handle(GetLineQuery(line_id=line_id))


# @! Create line
@router.post(
    "",
    response_model=ApiSingletonResponse[LineDto],
    dependencies=[AuthorizationDeps(permission=EPermission.LINE_WRITE)],
    name="Create line",
)
async def create_line(payload: CreateLineDto, dispatcher: DispatcherDeps):
    return await dispatcher.handle(CreateLineCommand(name=payload.name, note=payload.note))


# @! Update line
@router.put(
    "/{line_id}",
    response_model=ApiSingletonResponse[None],
    dependencies=[AuthorizationDeps(permission=EPermission.LINE_UPDATE)],
    name="Update line",
)
async def update_line(
    line_id: Annotated[int, Path()],
    payload: UpdateLineDto,
    dispatcher: DispatcherDeps,
):
    return await dispatcher.handle(
        UpdateLineCommand(line_id=line_id, name=payload.name, note=payload.note)
    )


# @! Delete line
@router.delete(
    "/{line_id}",
    response_model=ApiSingletonResponse[None],
    dependencies=[AuthorizationDeps(permission=EPermission.LINE_DELETE)],
    name="Delete line",
)
async def delete_line(
    line_id: Annotated[int, Path()],
    dispatcher: DispatcherDeps,
):
    return await dispatcher.handle(DeleteLineCommand(line_id=line_id))


# @! Delete any lines
@router.delete(
    "",
    response_model=ApiSingletonResponse[None],
    dependencies=[AuthorizationDeps(permission=EPermission.LINE_DELETE)],
    name="Delete any lines",
)
async def delete_any_lines(
    payload: DeleteAnyLineDto,
    dispatcher: DispatcherDeps,
):
    return await dispatcher.handle(DeleteAnyLinesCommand(line_ids=payload.line_ids))
