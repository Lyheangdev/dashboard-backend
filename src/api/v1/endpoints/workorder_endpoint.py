from typing import Annotated

from fastapi import APIRouter, Path, Query

from src.api.dependencies.authorization_deps import AuthorizationDeps
from src.api.dependencies.depatcher_deps import DispatcherDeps
from src.application.commands.workorder.create_workorder_command import CreateWorkorderCommand
from src.application.commands.workorder.delete_any_workorders_command import (
    DeleteAnyWorkordersCommand,
)
from src.application.commands.workorder.delete_workorder_command import DeleteWorkorderCommand
from src.application.commands.workorder.update_workorder_command import UpdateWorkorderCommand
from src.application.queries.workorder.get_workorder_query import GetWorkorderQuery
from src.application.queries.workorder.get_workorders_query import GetWorkordersQuery
from src.domain.dtos.response_dtos import (
    ApiCollectionResponse,
    ApiSingletonResponse,
    BasePagination,
)
from src.domain.dtos.workorder.workorder_dtos import (
    CreateWorkOrderDto,
    DeleteAnyWorkOrderDto,
    UpdateWorkOrderDto,
    WorkOrderDto,
)
from src.domain.enums.authorities_enum import EPermission
from src.domain.enums.endpoint_tag_enum import EApiTag
from src.infrastructure.logging.config import get_logger

logger = get_logger("WorkOrder Resource")
router = APIRouter(prefix="/admin/workorders", tags=[EApiTag.WORKORDER])


# @! Get all work orders
@router.get(
    "",
    response_model=ApiCollectionResponse[WorkOrderDto],
    dependencies=[AuthorizationDeps(permission=EPermission.WORKORDER_READ)],
    name="Get all work orders",
)
async def get_all_workorders(
    pageable: Annotated[BasePagination, Query()],
    dispatcher: DispatcherDeps,
):
    return await dispatcher.handle(
        GetWorkordersQuery(page=pageable.page, page_size=pageable.page_size)
    )


# @! Get work order
@router.get(
    "/{workorder_id}",
    response_model=ApiSingletonResponse[WorkOrderDto],
    dependencies=[AuthorizationDeps(permission=EPermission.WORKORDER_READ)],
    name="Get work order",
)
async def get_workorder(
    workorder_id: Annotated[int, Path()],
    dispatcher: DispatcherDeps,
):
    return await dispatcher.handle(GetWorkorderQuery(workorder_id=workorder_id))


# @! Create work order
@router.post(
    "",
    response_model=ApiSingletonResponse[WorkOrderDto],
    dependencies=[AuthorizationDeps(permission=EPermission.WORKORDER_WRITE)],
    name="Create work order",
)
async def create_workorder(
    payload: CreateWorkOrderDto,
    dispatcher: DispatcherDeps,
):
    return await dispatcher.handle(
        CreateWorkorderCommand(
            project_id=payload.project_id,
            code=payload.code,
            qty=payload.qty,
            status=payload.status,
            note=payload.note,
        )
    )


# @! Update work order
@router.put(
    "/{workorder_id}",
    response_model=ApiSingletonResponse[None],
    dependencies=[AuthorizationDeps(permission=EPermission.WORKORDER_UPDATE)],
    name="Update work order",
)
async def update_workorder(
    workorder_id: Annotated[int, Path()],
    payload: UpdateWorkOrderDto,
    dispatcher: DispatcherDeps,
):
    return await dispatcher.handle(
        UpdateWorkorderCommand(
            workorder_id=workorder_id,
            project_id=payload.project_id,
            code=payload.code,
            qty=payload.qty,
            status=payload.status,
            note=payload.note,
        )
    )


# @! Delete work order
@router.delete(
    "/{workorder_id}",
    response_model=ApiSingletonResponse[None],
    dependencies=[AuthorizationDeps(permission=EPermission.WORKORDER_DELETE)],
    name="Delete work order",
)
async def delete_workorder(
    workorder_id: Annotated[int, Path()],
    dispatcher: DispatcherDeps,
):
    return await dispatcher.handle(DeleteWorkorderCommand(workorder_id=workorder_id))


# @! Delete any work orders
@router.delete(
    "",
    response_model=ApiSingletonResponse[None],
    dependencies=[AuthorizationDeps(permission=EPermission.WORKORDER_DELETE)],
    name="Delete any work orders",
)
async def delete_any_workorders(
    payload: DeleteAnyWorkOrderDto,
    dispatcher: DispatcherDeps,
):
    return await dispatcher.handle(
        DeleteAnyWorkordersCommand(workorder_ids=payload.workorder_ids)
    )
