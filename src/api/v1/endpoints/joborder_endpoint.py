from typing import Annotated

from fastapi import APIRouter, Path, Query

from src.api.dependencies.authorization_deps import AuthorizationDeps
from src.api.dependencies.depatcher_deps import DispatcherDeps
from src.application.commands.joborder.create_joborder_command import CreateJobOrderCommand
from src.application.commands.joborder.delete_any_joborders_command import (
    DeleteAnyJobOrdersCommand,
)
from src.application.commands.joborder.delete_joborder_command import DeleteJobOrderCommand
from src.application.commands.joborder.update_joborder_command import UpdateJobOrderCommand
from src.application.queries.joborder.get_joborder_query import GetJobOrderQuery
from src.application.queries.joborder.get_joborders_query import GetJobOrdersQuery
from src.domain.dtos.joborder.joborder_dtos import (
    CreateJobOrderDto,
    DeleteAnyJobOrderDto,
    JobOrderDto,
    UpdateJobOrderDto,
)
from src.domain.dtos.response_dtos import (
    ApiCollectionResponse,
    ApiSingletonResponse,
    BasePagination,
)
from src.domain.enums.authorities_enum import EPermission
from src.domain.enums.endpoint_tag_enum import EApiTag
from src.infrastructure.logging.config import get_logger

logger = get_logger("JobOrder Resource")
router = APIRouter(prefix="/admin/joborders", tags=[EApiTag.JOBORDER])


# @! Get all job orders
@router.get(
    "",
    response_model=ApiCollectionResponse[JobOrderDto],
    dependencies=[AuthorizationDeps(permission=EPermission.JOBORDER_READ)],
    name="Get all job orders",
)
async def get_all_joborders(
    pageable: Annotated[BasePagination, Query()],
    dispatcher: DispatcherDeps,
):
    return await dispatcher.handle(
        GetJobOrdersQuery(page=pageable.page, page_size=pageable.page_size)
    )


# @! Get job order
@router.get(
    "/{joborder_id}",
    response_model=ApiSingletonResponse[JobOrderDto],
    dependencies=[AuthorizationDeps(permission=EPermission.JOBORDER_READ)],
    name="Get job order",
)
async def get_joborder(
    joborder_id: Annotated[int, Path()],
    dispatcher: DispatcherDeps,
):
    return await dispatcher.handle(GetJobOrderQuery(joborder_id=joborder_id))


# @! Create job order
@router.post(
    "",
    response_model=ApiSingletonResponse[JobOrderDto],
    dependencies=[AuthorizationDeps(permission=EPermission.JOBORDER_WRITE)],
    name="Create job order",
)
async def create_joborder(
    payload: CreateJobOrderDto,
    dispatcher: DispatcherDeps,
):
    return await dispatcher.handle(
        CreateJobOrderCommand(
            workorder_id=payload.workorder_id,
            status=payload.status,
            code=payload.code,
            note=payload.note,
        )
    )


# @! Update job order
@router.put(
    "/{joborder_id}",
    response_model=ApiSingletonResponse[None],
    dependencies=[AuthorizationDeps(permission=EPermission.JOBORDER_UPDATE)],
    name="Update job order",
)
async def update_joborder(
    joborder_id: Annotated[int, Path()],
    payload: UpdateJobOrderDto,
    dispatcher: DispatcherDeps,
):
    return await dispatcher.handle(
        UpdateJobOrderCommand(
            joborder_id=joborder_id,
            workorder_id=payload.workorder_id,
            status=payload.status,
            code=payload.code,
            note=payload.note,
        )
    )


# @! Delete job order
@router.delete(
    "/{joborder_id}",
    response_model=ApiSingletonResponse[None],
    dependencies=[AuthorizationDeps(permission=EPermission.JOBORDER_DELETE)],
    name="Delete job order",
)
async def delete_joborder(
    joborder_id: Annotated[int, Path()],
    dispatcher: DispatcherDeps,
):
    return await dispatcher.handle(DeleteJobOrderCommand(joborder_id=joborder_id))


# @! Delete any job orders
@router.delete(
    "",
    response_model=ApiSingletonResponse[None],
    dependencies=[AuthorizationDeps(permission=EPermission.JOBORDER_DELETE)],
    name="Delete any job orders",
)
async def delete_any_joborders(
    payload: DeleteAnyJobOrderDto,
    dispatcher: DispatcherDeps,
):
    return await dispatcher.handle(DeleteAnyJobOrdersCommand(joborder_ids=payload.joborder_ids))
