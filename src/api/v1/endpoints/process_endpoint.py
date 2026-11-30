from fastapi import APIRouter

from src.api.dependencies.authentication_deps import AuthenticationDeps
from src.api.dependencies.depatcher_deps import DispatcherDeps
from src.application.commands.process.create_process_command import CreateProcessCommand
from src.application.queries.process.get_processes_query import GetProcessesQuery
from src.domain.dtos.process.process_dtos import CraeteProcessDto, Process
from src.domain.dtos.response_dtos import ApiCollectionResponse, ApiSingletonResponse
from src.domain.enums.endpoint_tag_enum import EApiTag
from src.infrastructure.logging.config import get_logger

logger = get_logger("Cache Resource")
router = APIRouter(prefix="/admin/process", tags=[EApiTag.PROCESS])


@router.get(
    "",
    response_model=ApiCollectionResponse[Process],
    name="Get all processes",
)
async def get_all_processes(dispatcher: DispatcherDeps):
    return await dispatcher.handle(GetProcessesQuery(page=1, page_size=25))


@router.post(
    "",
    response_model=ApiSingletonResponse[None],
    name="Create process",
)
async def create_process(
    payload: CraeteProcessDto, user: AuthenticationDeps, dispatcher: DispatcherDeps
):
    return await dispatcher.handle(
        CreateProcessCommand(user_id=user.id, process=payload.process, note=payload.note)
    )
