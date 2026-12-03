from typing import Annotated

from fastapi import APIRouter, Path, Query

from src.api.dependencies.authorization_deps import AuthorizationDeps
from src.api.dependencies.depatcher_deps import DispatcherDeps
from src.application.commands.line_owner.create_line_owner_command import (
    CreateLineOwnerCommand,
)
from src.application.commands.line_owner.delete_any_line_owners_command import (
    DeleteAnyLineOwnersCommand,
)
from src.application.commands.line_owner.delete_line_owner_command import (
    DeleteLineOwnerCommand,
)
from src.application.commands.line_owner.update_line_owner_command import (
    UpdateLineOwnerCommand,
)
from src.application.queries.line_owner.get_line_owner_query import (
    GetLineOwnerQuery,
)
from src.application.queries.line_owner.get_line_owners_query import (
    GetLineOwnersQuery,
)
from src.domain.dtos.line_owner.line_owner_dtos import (
    CreateLineOwnerDto,
    DeleteAnyLineOwnerDto,
    LineOwnerDto,
    UpdateLineOwnerDto,
)
from src.domain.dtos.response_dtos import (
    ApiCollectionResponse,
    ApiSingletonResponse,
    BasePagination,
)
from src.domain.enums.authorities_enum import EPermission
from src.domain.enums.endpoint_tag_enum import EApiTag
from src.infrastructure.logging.config import get_logger

logger = get_logger("Line Owner Resource")
router = APIRouter(
    prefix="/admin/line-owners",
    tags=[EApiTag.LINE_OWNER],
)


# @! Get all line owners
@router.get(
    "",
    response_model=ApiCollectionResponse[LineOwnerDto],
    dependencies=[AuthorizationDeps(permission=EPermission.LINE_OWNER_READ)],
    name="Get all line owners",
)
async def get_all_line_owners(
    pageable: Annotated[BasePagination, Query()],
    dispatcher: DispatcherDeps,
):
    return await dispatcher.handle(
        GetLineOwnersQuery(
            page=pageable.page,
            page_size=pageable.page_size,
        )
    )


# @! Get line owner
@router.get(
    "/{line_owner_id}",
    response_model=ApiSingletonResponse[LineOwnerDto],
    dependencies=[AuthorizationDeps(permission=EPermission.LINE_OWNER_READ)],
    name="Get line owner",
)
async def get_line_owner(
    line_owner_id: Annotated[int, Path()],
    dispatcher: DispatcherDeps,
):
    return await dispatcher.handle(GetLineOwnerQuery(line_owner_id=line_owner_id))


# @! Create line owner
@router.post(
    "",
    response_model=ApiSingletonResponse[LineOwnerDto],
    dependencies=[AuthorizationDeps(permission=EPermission.LINE_OWNER_WRITE)],
    name="Create line owner",
)
async def create_line_owner(
    payload: CreateLineOwnerDto,
    dispatcher: DispatcherDeps,
):
    return await dispatcher.handle(
        CreateLineOwnerCommand(
            owner_id=payload.owner_id,
            line_process_id=payload.line_process_id,
            remark=payload.remark,
        )
    )


# @! Update line owner
@router.put(
    "/{line_owner_id}",
    response_model=ApiSingletonResponse[None],
    dependencies=[AuthorizationDeps(permission=EPermission.LINE_OWNER_UPDATE)],
    name="Update line owner",
)
async def update_line_owner(
    line_owner_id: Annotated[int, Path()],
    payload: UpdateLineOwnerDto,
    dispatcher: DispatcherDeps,
):
    return await dispatcher.handle(
        UpdateLineOwnerCommand(
            line_owner_id=line_owner_id,
            owner_id=payload.owner_id,
            line_process_id=payload.line_process_id,
            remark=payload.remark,
        )
    )


# @! Delete line owner
@router.delete(
    "/{line_owner_id}",
    response_model=ApiSingletonResponse[None],
    dependencies=[AuthorizationDeps(permission=EPermission.LINE_OWNER_DELETE)],
    name="Delete line owner",
)
async def delete_line_owner(
    line_owner_id: Annotated[int, Path()],
    dispatcher: DispatcherDeps,
):
    return await dispatcher.handle(DeleteLineOwnerCommand(line_owner_id=line_owner_id))


# @! Delete any line owners
@router.delete(
    "",
    response_model=ApiSingletonResponse[None],
    dependencies=[AuthorizationDeps(permission=EPermission.LINE_OWNER_DELETE)],
    name="Delete any line owners",
)
async def delete_any_line_owners(
    payload: DeleteAnyLineOwnerDto,
    dispatcher: DispatcherDeps,
):
    return await dispatcher.handle(
        DeleteAnyLineOwnersCommand(line_owner_ids=payload.line_owner_ids)
    )
