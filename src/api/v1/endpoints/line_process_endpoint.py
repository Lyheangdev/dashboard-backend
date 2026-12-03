from typing import Annotated

from fastapi import APIRouter, Path, Query

from src.api.dependencies.authorization_deps import AuthorizationDeps
from src.api.dependencies.depatcher_deps import DispatcherDeps
from src.application.commands.line_process.create_line_process_command import (
    CreateLineProcessCommand,
)
from src.application.commands.line_process.delete_any_line_processes_command import (
    DeleteAnyLineProcessesCommand,
)
from src.application.commands.line_process.delete_line_process_command import (
    DeleteLineProcessCommand,
)
from src.application.commands.line_process.update_line_process_command import (
    UpdateLineProcessCommand,
)
from src.application.queries.line_process.get_line_process_query import (
    GetLineProcessQuery,
)
from src.application.queries.line_process.get_line_processes_query import (
    GetLineProcessesQuery,
)
from src.domain.dtos.line_process.line_process_dtos import (
    CreateLineProcessDto,
    DeleteAnyLineProcessDto,
    LineProcessDto,
    UpdateLineProcessDto,
)
from src.domain.dtos.response_dtos import (
    ApiCollectionResponse,
    ApiSingletonResponse,
    BasePagination,
)
from src.domain.enums.authorities_enum import EPermission
from src.domain.enums.endpoint_tag_enum import EApiTag
from src.infrastructure.logging.config import get_logger

logger = get_logger("Line Process Resource")
router = APIRouter(
    prefix="/admin/line-processes",
    tags=[EApiTag.LINE_PROCESS],
)


# @! Get all line processes
@router.get(
    "",
    response_model=ApiCollectionResponse[LineProcessDto],
    dependencies=[AuthorizationDeps(permission=EPermission.LINE_PROCESS_READ)],
    name="Get all line processes",
)
async def get_all_line_processes(
    pageable: Annotated[BasePagination, Query()],
    dispatcher: DispatcherDeps,
):
    return await dispatcher.handle(
        GetLineProcessesQuery(
            page=pageable.page,
            page_size=pageable.page_size,
        )
    )


# @! Get line process
@router.get(
    "/{line_process_id}",
    response_model=ApiSingletonResponse[LineProcessDto],
    dependencies=[AuthorizationDeps(permission=EPermission.LINE_PROCESS_READ)],
    name="Get line process",
)
async def get_line_process(
    line_process_id: Annotated[int, Path()],
    dispatcher: DispatcherDeps,
):
    return await dispatcher.handle(GetLineProcessQuery(line_process_id=line_process_id))


# @! Create line process
@router.post(
    "",
    response_model=ApiSingletonResponse[LineProcessDto],
    dependencies=[AuthorizationDeps(permission=EPermission.LINE_PROCESS_WRITE)],
    name="Create line process",
)
async def create_line_process(
    payload: CreateLineProcessDto,
    dispatcher: DispatcherDeps,
):
    return await dispatcher.handle(
        CreateLineProcessCommand(
            process_id=payload.process_id,
            line_id=payload.line_id,
            status=payload.status,
            remark=payload.remark,
        )
    )


# @! Update line process
@router.put(
    "/{line_process_id}",
    response_model=ApiSingletonResponse[None],
    dependencies=[AuthorizationDeps(permission=EPermission.LINE_PROCESS_UPDATE)],
    name="Update line process",
)
async def update_line_process(
    line_process_id: Annotated[int, Path()],
    payload: UpdateLineProcessDto,
    dispatcher: DispatcherDeps,
):
    return await dispatcher.handle(
        UpdateLineProcessCommand(
            line_process_id=line_process_id,
            process_id=payload.process_id,
            line_id=payload.line_id,
            status=payload.status,
            remark=payload.remark,
        )
    )


# @! Delete line process
@router.delete(
    "/{line_process_id}",
    response_model=ApiSingletonResponse[None],
    dependencies=[AuthorizationDeps(permission=EPermission.LINE_PROCESS_DELETE)],
    name="Delete line process",
)
async def delete_line_process(
    line_process_id: Annotated[int, Path()],
    dispatcher: DispatcherDeps,
):
    return await dispatcher.handle(DeleteLineProcessCommand(line_process_id=line_process_id))


# @! Delete any line processes
@router.delete(
    "",
    response_model=ApiSingletonResponse[None],
    dependencies=[AuthorizationDeps(permission=EPermission.LINE_PROCESS_DELETE)],
    name="Delete any line processes",
)
async def delete_any_line_processes(
    payload: DeleteAnyLineProcessDto,
    dispatcher: DispatcherDeps,
):
    return await dispatcher.handle(
        DeleteAnyLineProcessesCommand(line_process_ids=payload.line_process_ids)
    )
