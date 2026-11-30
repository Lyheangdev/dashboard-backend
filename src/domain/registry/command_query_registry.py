# COMMANDS REGISTRATION
from src.application.commands.asset.create_asset_command import CreateAssetCommand
from src.application.commands.asset.delete_asset_command import DeleteAssetCommand
from src.application.commands.asset.update_asset_command import UpdateAssetCommand
from src.application.commands.permission.create_permission_command import CreatePermissionCommand
from src.application.commands.permission.delete_any_permissions_command import (
    DeleteAnyPermissionsCommand,
)
from src.application.commands.permission.delete_permission_command import DeletePermissionCommand
from src.application.commands.process.create_process_command import CreateProcessCommand
from src.application.commands.process.delete_process_command import DeleteProcessCommand
from src.application.commands.process.update_process_command import UpdateProcessCommand

# HANDLERS REGISTRATION
from src.application.handlers.asset.create_asset_handler import CreateAssetHandler
from src.application.handlers.asset.delete_asset_handler import DeleteAssetHandler
from src.application.handlers.asset.update_asset_handler import UpdateAssetHandler
from src.application.handlers.permission.create_permission_handler import CreatePermissionHandler
from src.application.handlers.permission.delete_any_permissions_handler import (
    DeleteAnyPermissionsHandler,
)
from src.application.handlers.permission.delete_permission_handler import DeletePermissionHandler
from src.application.handlers.permission.get_permissions_handler import GetPermissionsHandler
from src.application.handlers.process.create_process_handler import CreateProcessHandler
from src.application.handlers.process.delete_process_handler import DeleteProcessHandler
from src.application.handlers.process.get_process_handler import GetProcessHandler
from src.application.handlers.process.get_processes_handler import GetProcessesHandler
from src.application.handlers.process.update_process_handler import UpdateProcessHandler

# QUERIES REGISTRATION
from src.application.queries.permission.get_permissions_query import GetPermissionsQuery
from src.application.queries.process.get_process_query import GetProcessQuery
from src.application.queries.process.get_processes_query import GetProcessesQuery

# Base sentiment type
from src.domain.registry.dependency_sentimen_type import Registration

type RegisterApplicationCQType = dict[type, Registration]


# Register command,query to its respective handler
def register_application_cqs() -> RegisterApplicationCQType:
    return {
        CreateProcessCommand: Registration(CreateProcessHandler),
        UpdateProcessCommand: Registration(UpdateProcessHandler),
        DeleteProcessCommand: Registration(DeleteProcessHandler),
        GetProcessesQuery: Registration(GetProcessesHandler),
        GetProcessQuery: Registration(GetProcessHandler),
        CreateAssetCommand: Registration(CreateAssetHandler),
        UpdateAssetCommand: Registration(UpdateAssetHandler),
        DeleteAssetCommand: Registration(DeleteAssetHandler),
        CreatePermissionCommand: Registration(CreatePermissionHandler),
        GetPermissionsQuery: Registration(GetPermissionsHandler),
        DeletePermissionCommand: Registration(DeletePermissionHandler),
        DeleteAnyPermissionsCommand: Registration(DeleteAnyPermissionsHandler),
    }
