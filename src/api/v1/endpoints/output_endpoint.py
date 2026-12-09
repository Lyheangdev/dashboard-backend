from typing import Annotated

from fastapi import APIRouter, Path, Query

from src.api.dependencies.authorization_deps import AuthorizationDeps
from src.api.dependencies.depatcher_deps import DispatcherDeps
from src.application.commands.output.create_output_command import CreateOutputCommand
from src.application.commands.output.delete_any_outputs_command import DeleteAnyOutputsCommand
from src.application.commands.output.delete_output_command import DeleteOutputCommand
from src.application.commands.output.update_output_command import UpdateOutputCommand
from src.application.queries.output.get_output_query import GetOutputQuery
from src.application.queries.output.get_outputs_query import GetOutputsQuery
from src.domain.dtos.output.output_dtos import (
    CreateOutputDto,
    DeleteAnyOutputDto,
    OutputDto,
    OutputPagination,
    UpdateOutputDto,
)
from src.domain.dtos.response_dtos import (
    ApiCollectionResponse,
    ApiSingletonResponse,
)
from src.domain.enums.authorities_enum import EPermission
from src.domain.enums.endpoint_tag_enum import EApiTag
from src.domain.utils.time_helper import to_utc
from src.infrastructure.logging.config import get_logger

logger = get_logger("Output Resource")
router = APIRouter(prefix="/admin/outputs", tags=[EApiTag.OUTPUT])


# @! Get all outputs
@router.get(
    "",
    response_model=ApiCollectionResponse[OutputDto],
    dependencies=[AuthorizationDeps(permission=EPermission.YIELD_READ)],
    name="Get all outputs",
)
async def get_all_outputs(
    params: Annotated[OutputPagination, Query()],
    dispatcher: DispatcherDeps,
):
    return await dispatcher.handle(
        GetOutputsQuery(
            page=params.page,
            page_size=params.page_size,
            search=params.search,
            project_id=params.project_id,
            process_id=params.process_id,
            workorder_id=params.workorder_id,
            joborder_id=params.joborder_id,
            line_process_id=params.line_process_id,
            shift=params.shift,
            status=params.status,
            publish_date=params.publish_date,
            output_yield=params.output_yield,
        )
    )


# @! Get output
@router.get(
    "/{output_id}",
    response_model=ApiSingletonResponse[OutputDto],
    dependencies=[AuthorizationDeps(permission=EPermission.YIELD_READ)],
    name="Get output",
)
async def get_output(
    output_id: Annotated[int, Path()],
    dispatcher: DispatcherDeps,
):
    return await dispatcher.handle(GetOutputQuery(output_id=output_id))


# @! Create output
@router.post(
    "",
    response_model=ApiSingletonResponse[None],
    dependencies=[AuthorizationDeps(permission=EPermission.YIELD_WRITE)],
    name="Create output",
)
async def create_output(payload: CreateOutputDto, dispatcher: DispatcherDeps):
    return await dispatcher.handle(
        CreateOutputCommand(
            process_id=payload.process_id,
            project_id=payload.project_id,
            jo_id=payload.jo_id,
            wo_id=payload.wo_id,
            output_actual=payload.output_actual,
            output_yield=payload.output_yield,
            cycle_time=payload.cycle_time,
            defect_qty=payload.defect_qty,
            defection_info_id=payload.defection_info_id,
            downtime_info_id=payload.downtime_info_id,
            downtime_minutes=payload.downtime_minutes,
            location_id=payload.location_id,
            line_process_id=payload.line_process_id,
            shift=payload.shift,
            remark=payload.remark,
            status=payload.status,
            operation_ratio=payload.operation_ratio,
            start_datetime=to_utc(payload.start_datetime),
            end_datetime=to_utc(payload.end_datetime),
            publish_date=payload.publish_date,
        )
    )


# @! Update output
@router.put(
    "/{output_id}",
    response_model=ApiSingletonResponse[None],
    dependencies=[AuthorizationDeps(permission=EPermission.YIELD_UPDATE)],
    name="Update output",
)
async def update_output(
    output_id: Annotated[int, Path()],
    payload: UpdateOutputDto,
    dispatcher: DispatcherDeps,
):
    return await dispatcher.handle(
        UpdateOutputCommand(
            output_id=output_id,
            process_id=payload.process_id,
            project_id=payload.project_id,
            jo_id=payload.jo_id,
            wo_id=payload.wo_id,
            output_actual=payload.output_actual,
            output_yield=payload.output_yield,
            cycle_time=payload.cycle_time,
            defect_qty=payload.defect_qty,
            defection_info_id=payload.defection_info_id,
            downtime_info_id=payload.downtime_info_id,
            downtime_minutes=payload.downtime_minutes,
            location_id=payload.location_id,
            line_process_id=payload.line_process_id,
            shift=payload.shift,
            remark=payload.remark,
            status=payload.status,
            operation_ratio=payload.operation_ratio,
            start_datetime=to_utc(payload.start_datetime)
            if payload.start_datetime is not None
            else None,
            end_datetime=to_utc(payload.end_datetime)
            if payload.end_datetime is not None
            else None,
            publish_date=payload.publish_date,
        )
    )


# @! Delete output
@router.delete(
    "/{output_id}",
    response_model=ApiSingletonResponse[None],
    dependencies=[AuthorizationDeps(permission=EPermission.YIELD_DELETE)],
    name="Delete output",
)
async def delete_output(
    output_id: Annotated[int, Path()],
    dispatcher: DispatcherDeps,
):
    return await dispatcher.handle(DeleteOutputCommand(output_id=output_id))


# @! Delete any outputs
@router.delete(
    "",
    response_model=ApiSingletonResponse[None],
    dependencies=[AuthorizationDeps(permission=EPermission.YIELD_DELETE)],
    name="Delete any outputs",
)
async def delete_any_outputs(
    payload: DeleteAnyOutputDto,
    dispatcher: DispatcherDeps,
):
    return await dispatcher.handle(DeleteAnyOutputsCommand(output_ids=payload.output_ids))
