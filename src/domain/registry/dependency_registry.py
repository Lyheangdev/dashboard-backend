from typing import Callable

from sqlalchemy.ext.asyncio import AsyncSession

from src.infrastructure.repositories.asset.asset_repository import AssetRepositoy
from src.infrastructure.repositories.permission.permission_repository import PermissionRepositoy
from src.infrastructure.repositories.process.process_repository import ProcessRepositoy
from src.infrastructure.repositories.user.user_repository import UserRepositoy

type RegisterApplicationDependenciesType = dict[type, Callable[[AsyncSession], object]]


# We can register any class not only repository
def register_application_dependencies() -> RegisterApplicationDependenciesType:
    return {
        ProcessRepositoy: lambda async_session: ProcessRepositoy(async_session),
        UserRepositoy: lambda async_session: UserRepositoy(async_session),
        AssetRepositoy: lambda async_session: AssetRepositoy(async_session),
        PermissionRepositoy: lambda async_session: PermissionRepositoy(async_session),
    }
