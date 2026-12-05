from typing import Callable

from sqlalchemy.ext.asyncio import AsyncSession

# Service Injection
from src.domain.services.auditing_service import AudittingService
from src.infrastructure.repositories.asset.asset_repository import AssetRepositoy
from src.infrastructure.repositories.auditting.auditting_repository import AudittingRepositoy
from src.infrastructure.repositories.customer.customer_repository import CustomerRepositoy
from src.infrastructure.repositories.defection_info.defection_info_repository import (
    DefectionInfoRepositoy,
)
from src.infrastructure.repositories.downtime_info.donwtime_repository import (
    DowntimeInfoRepositoy,
)
from src.infrastructure.repositories.joborder.joborder_repository import JobOrderRepository
from src.infrastructure.repositories.line.line_repository import LineRepository
from src.infrastructure.repositories.line_owner.line_owner_repository import LineOwnerRepository
from src.infrastructure.repositories.line_process.line_process_repository import (
    LineProcessRepository,
)
from src.infrastructure.repositories.location.location_repository import LocationRepositoy
from src.infrastructure.repositories.output.output_repository import OutputRepository
from src.infrastructure.repositories.permission.permission_repository import PermissionRepositoy
from src.infrastructure.repositories.process.process_repository import ProcessRepositoy
from src.infrastructure.repositories.project.project_repository import ProjectRepository
from src.infrastructure.repositories.role.role_repository import RoleRepository
from src.infrastructure.repositories.user.user_repository import UserRepositoy
from src.infrastructure.repositories.view.view_repository import ViewRepositoy
from src.infrastructure.repositories.workorder.workorder_repository import WorkOrderRepository

type RegisterApplicationDependenciesType = dict[type, Callable[[AsyncSession], object]]


# We can register any class not only repository
def register_application_dependencies() -> RegisterApplicationDependenciesType:
    return {
        ProcessRepositoy: lambda async_session: ProcessRepositoy(async_session),
        UserRepositoy: lambda async_session: UserRepositoy(async_session),
        AssetRepositoy: lambda async_session: AssetRepositoy(async_session),
        PermissionRepositoy: lambda async_session: PermissionRepositoy(async_session),
        RoleRepository: lambda async_session: RoleRepository(async_session),
        ViewRepositoy: lambda async_session: ViewRepositoy(async_session),
        AudittingRepositoy: lambda async_session: AudittingRepositoy(async_session),
        DowntimeInfoRepositoy: lambda async_session: DowntimeInfoRepositoy(async_session),
        CustomerRepositoy: lambda async_session: CustomerRepositoy(async_session),
        DefectionInfoRepositoy: lambda async_session: DefectionInfoRepositoy(async_session),
        LocationRepositoy: lambda async_session: LocationRepositoy(async_session),
        ProjectRepository: lambda async_session: ProjectRepository(async_session),
        LineRepository: lambda async_session: LineRepository(async_session),
        LineProcessRepository: lambda async_session: LineProcessRepository(async_session),
        LineOwnerRepository: lambda async_session: LineOwnerRepository(async_session),
        WorkOrderRepository: lambda async_session: WorkOrderRepository(async_session),
        JobOrderRepository: lambda async_session: JobOrderRepository(async_session),
        OutputRepository: lambda async_session: OutputRepository(async_session),
        AudittingService: lambda async_session: AudittingService(async_session),
    }
