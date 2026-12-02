from typing import Annotated

from fastapi import APIRouter, Path, Query

from src.api.dependencies.authorization_deps import AuthorizationDeps
from src.api.dependencies.depatcher_deps import DispatcherDeps
from src.application.commands.process.create_process_command import CreateProcessCommand
from src.application.commands.process.delete_any_processes_command import (
    DeleteAnyProcessesCommand,
)
from src.application.commands.process.delete_process_command import DeleteProcessCommand
from src.application.commands.process.update_process_command import UpdateProcessCommand
from src.application.queries.process.get_process_query import GetProcessQuery
from src.application.queries.process.get_processes_query import GetProcessesQuery
from src.domain.dtos.process.process_dtos import (
    CreateProcessDto,
    DeleteAnyProcessesDto,
    ProcessDto,
    UpdateProcessDto,
)
from src.domain.dtos.response_dtos import (
    ApiCollectionResponse,
    ApiSingletonResponse,
    BasePagination,
)
from src.domain.enums.authorities_enum import EPermission
from src.domain.enums.endpoint_tag_enum import EApiTag
from src.infrastructure.logging.config import get_logger

logger = get_logger("Process Resource")
router = APIRouter(prefix="/admin/processes", tags=[EApiTag.PROCESS])


# @! Get all processes
@router.get(
    "",
    response_model=ApiCollectionResponse[ProcessDto],
    dependencies=[AuthorizationDeps(permission=EPermission.PROCESS_READ)],
    name="Get all processes",
)
async def get_all_processes(
    pageable: Annotated[BasePagination, Query()], dispatcher: DispatcherDeps
):
    return await dispatcher.handle(
        GetProcessesQuery(page=pageable.page, page_size=pageable.page_size)
    )


# @! Get process
@router.get(
    "/{process_id}",
    response_model=ApiSingletonResponse[ProcessDto],
    dependencies=[AuthorizationDeps(permission=EPermission.PROCESS_READ)],
    name="Get process",
)
async def get_process(process_id: Annotated[int, Path()], dispatcher: DispatcherDeps):
    return await dispatcher.handle(GetProcessQuery(process_id=process_id))


# @! Create process
@router.post(
    "",
    response_model=ApiSingletonResponse[ProcessDto],
    dependencies=[AuthorizationDeps(permission=EPermission.PROCESS_WRITE)],
    name="Create process",
)
async def create_process(payload: CreateProcessDto, dispatcher: DispatcherDeps):
    return await dispatcher.handle(
        CreateProcessCommand(process=payload.process, note=payload.note)
    )


# @! Update process
@router.put(
    "/{process_id}",
    response_model=ApiSingletonResponse[None],
    dependencies=[AuthorizationDeps(permission=EPermission.PROCESS_UPDATE)],
    name="Update process",
)
async def update_process(
    process_id: Annotated[int, Path()], payload: UpdateProcessDto, dispatcher: DispatcherDeps
):
    return await dispatcher.handle(
        UpdateProcessCommand(process_id=process_id, process=payload.process, note=payload.note)
    )


# @! Delete process
@router.delete(
    "/{process_id}",
    response_model=ApiSingletonResponse[None],
    dependencies=[AuthorizationDeps(permission=EPermission.PROCESS_UPDATE)],
    name="Delete process",
)
async def delete_process(process_id: Annotated[int, Path()], dispatcher: DispatcherDeps):
    return await dispatcher.handle(DeleteProcessCommand(process_id=process_id))


# @! Delete any processes
@router.delete(
    "",
    response_model=ApiSingletonResponse[None],
    dependencies=[AuthorizationDeps(permission=EPermission.PROCESS_DELETE)],
    name="Delete any processes",
)
async def delete_any_processes(payload: DeleteAnyProcessesDto, dispatcher: DispatcherDeps):
    return await dispatcher.handle(DeleteAnyProcessesCommand(process_ids=payload.process_ids))
