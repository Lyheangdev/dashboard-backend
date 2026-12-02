from typing import Annotated

from fastapi import APIRouter, Path, Query

from src.api.dependencies.authorization_deps import AuthorizationDeps
from src.api.dependencies.depatcher_deps import DispatcherDeps
from src.application.commands.downtime_info.create_downtime_info_command import (
    CreatDowtimeInfoCommand,
)
from src.application.commands.downtime_info.delete_any_downtime_infos_command import (
    DeleteAnyDowntimeInfosCommand,
)
from src.application.commands.downtime_info.delete_downtime_info_command import (
    DeleteDowntimeInfoCommand,
)
from src.application.commands.downtime_info.update_downtime_info_command import (
    UpdateDowtimeInfoCommand,
)
from src.application.queries.downtime_info.get_downtime_info_query import GetDowntimeInfoQuery
from src.application.queries.downtime_info.get_downtime_infos_query import GetDowntimeInfosQuery
from src.domain.dtos.downtime_info.downtime_info_dtos import (
    CreateDowntimeInfoDto,
    DeleteAnyDowntimeInfoDto,
    DowntimeInfoDto,
    UpdateDowntimeInfoDto,
)
from src.domain.dtos.response_dtos import (
    ApiCollectionResponse,
    ApiSingletonResponse,
    BasePagination,
)
from src.domain.enums.authorities_enum import EPermission
from src.domain.enums.endpoint_tag_enum import EApiTag
from src.infrastructure.logging.config import get_logger

logger = get_logger("Downtime Info Resource")
router = APIRouter(prefix="/admin/downtime_infos", tags=[EApiTag.DEFECTION_INFO])


# @! Get all downtime_info
@router.get(
    "",
    response_model=ApiCollectionResponse[DowntimeInfoDto],
    dependencies=[AuthorizationDeps(permission=EPermission.DOWNTIME_INFO_READ)],
    name="Get all downtime_info",
)
async def get_all_downtime_info(
    pageable: Annotated[BasePagination, Query()], dispatcher: DispatcherDeps
):
    return await dispatcher.handle(
        GetDowntimeInfosQuery(page=pageable.page, page_size=pageable.page_size)
    )


# @! Get downtime info
@router.get(
    "/{downtime_info_id}",
    response_model=ApiSingletonResponse[DowntimeInfoDto],
    dependencies=[AuthorizationDeps(permission=EPermission.DOWNTIME_INFO_READ)],
    name="Get downtime info",
)
async def get_dowtime_info(downtime_info_id: Annotated[int, Path()], dispatcher: DispatcherDeps):
    return await dispatcher.handle(GetDowntimeInfoQuery(downtime_info_id=downtime_info_id))


# @! Create downtime info
@router.post(
    "",
    response_model=ApiSingletonResponse[DowntimeInfoDto],
    dependencies=[AuthorizationDeps(permission=EPermission.DOWNTIME_INFO_WRITE)],
    name="Create donwtime info",
)
async def create_dowtime_info(payload: CreateDowntimeInfoDto, dispatcher: DispatcherDeps):
    return await dispatcher.handle(
        CreatDowtimeInfoCommand(code=payload.code, symptom=payload.symptom, remark=payload.remark)
    )


# @! Update downtime info
@router.put(
    "/{downtime_info_id}",
    response_model=ApiSingletonResponse[None],
    dependencies=[AuthorizationDeps(permission=EPermission.DOWNTIME_INFO_UPDATE)],
    name="Update downtime info",
)
async def update_dowtime_info(
    downtime_info_id: Annotated[int, Path()],
    payload: UpdateDowntimeInfoDto,
    dispatcher: DispatcherDeps,
):
    return await dispatcher.handle(
        UpdateDowtimeInfoCommand(
            downtime_info_id=downtime_info_id,
            code=payload.code,
            symptom=payload.symptom,
            remark=payload.remark,
        )
    )


# @! Delete downtime info
@router.delete(
    "/{downtime_info_id}",
    response_model=ApiSingletonResponse[None],
    dependencies=[AuthorizationDeps(permission=EPermission.DOWNTIME_INFO_DELETE)],
    name="Delete downtime info",
)
async def delete_dowtime_info(
    downtime_info_id: Annotated[int, Path()], dispatcher: DispatcherDeps
):
    return await dispatcher.handle(DeleteDowntimeInfoCommand(downtime_info_id=downtime_info_id))


# @! Delete any downtime_info
@router.delete(
    "",
    response_model=ApiSingletonResponse[None],
    dependencies=[AuthorizationDeps(permission=EPermission.DOWNTIME_INFO_DELETE)],
    name="Delete any downtime_info",
)
async def delete_any_downtime_info(payload: DeleteAnyDowntimeInfoDto, dispatcher: DispatcherDeps):
    return await dispatcher.handle(
        DeleteAnyDowntimeInfosCommand(downtime_info_ids=payload.downtime_info_ids)
    )
