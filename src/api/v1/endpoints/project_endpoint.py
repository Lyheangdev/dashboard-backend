from typing import Annotated

from fastapi import APIRouter, Path, Query

from src.api.dependencies.authorization_deps import AuthorizationDeps
from src.api.dependencies.depatcher_deps import DispatcherDeps
from src.application.commands.project.create_project_command import CreateProjectCommand
from src.application.commands.project.delete_any_projects_command import (
    DeleteAnyProjectsCommand,
)
from src.application.commands.project.delete_project_command import DeleteProjectCommand
from src.application.commands.project.update_project_command import UpdateProjectCommand
from src.application.queries.project.get_project_query import GetProjectQuery
from src.application.queries.project.get_projects_query import GetProjectsQuery
from src.domain.dtos.project.project_dtos import (
    CreateProjectDto,
    DeleteAnyProjectDto,
    ProjectDto,
    UpdateProjectDto,
)
from src.domain.dtos.response_dtos import (
    ApiCollectionResponse,
    ApiSingletonResponse,
    BasePagination,
)
from src.domain.enums.authorities_enum import EPermission
from src.domain.enums.endpoint_tag_enum import EApiTag
from src.infrastructure.logging.config import get_logger

logger = get_logger("Project Resource")
router = APIRouter(prefix="/admin/projects", tags=[EApiTag.PROJECT])


# @! Get all projects
@router.get(
    "",
    response_model=ApiCollectionResponse[ProjectDto],
    dependencies=[AuthorizationDeps(permission=EPermission.PROCESS_READ)],
    name="Get all projects",
)
async def get_all_projects(
    pageable: Annotated[BasePagination, Query()], dispatcher: DispatcherDeps
):
    return await dispatcher.handle(
        GetProjectsQuery(page=pageable.page, page_size=pageable.page_size)
    )


# @! Get project
@router.get(
    "/{project_id}",
    response_model=ApiSingletonResponse[ProjectDto],
    dependencies=[AuthorizationDeps(permission=EPermission.PROJECT_READ)],
    name="Get project",
)
async def get_project(project_id: Annotated[int, Path()], dispatcher: DispatcherDeps):
    return await dispatcher.handle(GetProjectQuery(project_id=project_id))


# @! Create project
@router.post(
    "",
    response_model=ApiSingletonResponse[ProjectDto],
    dependencies=[AuthorizationDeps(permission=EPermission.PROJECT_WRITE)],
    name="Create project",
)
async def create_project(payload: CreateProjectDto, dispatcher: DispatcherDeps):
    return await dispatcher.handle(
        CreateProjectCommand(
            customer_id=payload.customer_id,
            name=payload.name,
            unit_per_hour=payload.unit_per_hour,
            note=payload.note,
        )
    )


# @! Update project
@router.put(
    "/{project_id}",
    response_model=ApiSingletonResponse[None],
    dependencies=[AuthorizationDeps(permission=EPermission.PROJECT_UPDATE)],
    name="Update project",
)
async def update_project(
    project_id: Annotated[int, Path()],
    payload: UpdateProjectDto,
    dispatcher: DispatcherDeps,
):
    return await dispatcher.handle(
        UpdateProjectCommand(
            project_id=project_id,
            customer_id=payload.customer_id,
            name=payload.name,
            unit_per_hour=payload.unit_per_hour,
            note=payload.note,
        )
    )


# @! Delete project
@router.delete(
    "/{project_id}",
    response_model=ApiSingletonResponse[None],
    dependencies=[AuthorizationDeps(permission=EPermission.PROJECT_DELETE)],
    name="Delete project",
)
async def delete_project(project_id: Annotated[int, Path()], dispatcher: DispatcherDeps):
    return await dispatcher.handle(DeleteProjectCommand(project_id=project_id))


# @! Delete any projects
@router.delete(
    "",
    response_model=ApiSingletonResponse[None],
    dependencies=[AuthorizationDeps(permission=EPermission.PROJECT_DELETE)],
    name="Delete any projects",
)
async def delete_any_projects(payload: DeleteAnyProjectDto, dispatcher: DispatcherDeps):
    return await dispatcher.handle(DeleteAnyProjectsCommand(project_ids=payload.project_ids))
