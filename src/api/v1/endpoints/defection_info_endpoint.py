from typing import Annotated

from fastapi import APIRouter, Path, Query

from src.api.dependencies.authorization_deps import AuthorizationDeps
from src.api.dependencies.depatcher_deps import DispatcherDeps
from src.application.commands.defection_info.create_defection_info_command import (
    CreateDefectionInfoCommand,
)
from src.application.commands.defection_info.delete_any_defection_infos_command import (
    DeleteAnyDefectionInfosCommand,
)
from src.application.commands.defection_info.delete_defection_info_command import (
    DeleteDefectionInfoCommand,
)
from src.application.commands.defection_info.update_defection_info_command import (
    UpdateDefectionInfoCommand,
)
from src.application.queries.defection_info.get_defection_info_query import GetDefectionInfoQuery
from src.application.queries.defection_info.get_defection_infos_query import (
    GetDefectionInfosQuery,
)
from src.domain.dtos.defection_info.defection_info_dtos import (
    CreateDefectionInfoDto,
    DefectionInfoDto,
    DeleteAnyDefectionInfoDto,
    UpdateDefectionInfoDto,
)
from src.domain.dtos.response_dtos import (
    ApiCollectionResponse,
    ApiSingletonResponse,
    BasePagination,
)
from src.domain.enums.authorities_enum import EPermission
from src.domain.enums.endpoint_tag_enum import EApiTag
from src.infrastructure.logging.config import get_logger

logger = get_logger("Defection Info Resource")
router = APIRouter(prefix="/admin/defection_infos", tags=[EApiTag.DEFECTION_INFO])


# @! Get all defection_info
@router.get(
    "",
    response_model=ApiCollectionResponse[DefectionInfoDto],
    dependencies=[AuthorizationDeps(permission=EPermission.DEFECTION_INFO_READ)],
    name="Get all defection_info",
)
async def get_all_defection_info(
    pageable: Annotated[BasePagination, Query()], dispatcher: DispatcherDeps
):
    return await dispatcher.handle(
        GetDefectionInfosQuery(page=pageable.page, page_size=pageable.page_size)
    )


# @! Get defection info
@router.get(
    "/{defection_info_id}",
    response_model=ApiSingletonResponse[DefectionInfoDto],
    dependencies=[AuthorizationDeps(permission=EPermission.DEFECTION_INFO_READ)],
    name="Get defection info",
)
async def get_defection_info(
    defection_info_id: Annotated[int, Path()], dispatcher: DispatcherDeps
):
    return await dispatcher.handle(GetDefectionInfoQuery(defection_info_id=defection_info_id))


# @! Create defection info
@router.post(
    "",
    response_model=ApiSingletonResponse[DefectionInfoDto],
    dependencies=[AuthorizationDeps(permission=EPermission.DEFECTION_INFO_WRITE)],
    name="Create defection info",
)
async def create_defection_info(payload: CreateDefectionInfoDto, dispatcher: DispatcherDeps):
    return await dispatcher.handle(
        CreateDefectionInfoCommand(mode=payload.mode, note=payload.note)
    )


# @! Update defection info
@router.put(
    "/{defection_info_id}",
    response_model=ApiSingletonResponse[None],
    dependencies=[AuthorizationDeps(permission=EPermission.DEFECTION_INFO_UPDATE)],
    name="Update defection info",
)
async def update_defectino_info(
    defection_info_id: Annotated[int, Path()],
    payload: UpdateDefectionInfoDto,
    dispatcher: DispatcherDeps,
):
    return await dispatcher.handle(
        UpdateDefectionInfoCommand(
            defection_info_id=defection_info_id, mode=payload.mode, note=payload.note
        )
    )


# @! Delete defection info
@router.delete(
    "/{defection_info_id}",
    response_model=ApiSingletonResponse[None],
    dependencies=[AuthorizationDeps(permission=EPermission.DEFECTION_INFO_DELETE)],
    name="Delete defection info",
)
async def delete_defection_info(
    defection_info_id: Annotated[int, Path()], dispatcher: DispatcherDeps
):
    return await dispatcher.handle(
        DeleteDefectionInfoCommand(defection_info_id=defection_info_id)
    )


# @! Delete any defection_info
@router.delete(
    "",
    response_model=ApiSingletonResponse[None],
    dependencies=[AuthorizationDeps(permission=EPermission.DEFECTION_INFO_DELETE)],
    name="Delete any defection info",
)
async def delete_any_defection_info(
    payload: DeleteAnyDefectionInfoDto, dispatcher: DispatcherDeps
):
    return await dispatcher.handle(
        DeleteAnyDefectionInfosCommand(defection_info_ids=payload.defection_info_ids)
    )
