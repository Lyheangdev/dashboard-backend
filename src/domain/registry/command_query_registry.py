# --------------------------------------
#         COMMANDS REGISTRATION
# --------------------------------------
from src.application.commands.asset.create_asset_command import CreateAssetCommand  # noqa: I001
from src.application.commands.asset.delete_asset_command import DeleteAssetCommand
from src.application.commands.asset.update_asset_command import UpdateAssetCommand
from src.application.commands.customer.create_customer_command import CreateCustomerCommand
from src.application.commands.customer.delete_any_customers_command import (
    DeleteAnyCustomerCommand,
)
from src.application.commands.customer.delete_customer_command import DeleteCustomerCommand
from src.application.commands.customer.update_customer_command import UpdateCustomerCommand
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
from src.application.commands.location.create_location_command import CreateLocationCommand
from src.application.commands.location.delete_any_locations_command import (
    DeleteAnyLocationsCommand,
)
from src.application.commands.location.delete_location_command import DeleteLocationCommand
from src.application.commands.location.update_location_command import UpdateLocationCommand
from src.application.commands.permission.create_permission_command import CreatePermissionCommand
from src.application.commands.permission.delete_any_permissions_command import (
    DeleteAnyPermissionsCommand,
)
from src.application.commands.permission.delete_permission_command import DeletePermissionCommand
from src.application.commands.process.create_process_command import CreateProcessCommand
from src.application.commands.process.delete_any_processes_command import (
    DeleteAnyProcessesCommand,
)
from src.application.commands.process.delete_process_command import DeleteProcessCommand
from src.application.commands.process.update_process_command import UpdateProcessCommand
from src.application.commands.role.add_permissions_to_role_command import (
    AddPermissionsToRoleCommand,
)
from src.application.commands.role.create_role_command import CreateRoleCommand
from src.application.commands.role.delete_any_roles_command import DeleteAnyRolesCommand
from src.application.commands.role.delete_role_command import DeleteRoleCommand
from src.application.commands.role.remove_permissions_from_role_command import (
    RemovePermissionsToRoleCommand,
)
from src.application.commands.role.update_role_command import UpdateRoleCommand
from src.application.commands.system_access.add_role_to_user_command import AddRoleToUserCommand
from src.application.commands.system_access.unlink_role_from_user_command import (
    UnlinkRoleFromUserCommand,
)
from src.application.commands.system_access.update_role_to_user_command import (
    UpdateRoleToUserCommand,
)
from src.application.commands.user.create_user_command import CreateUserCommmand
from src.application.commands.user.delete_any_users_command import DeleteAnyUsersCommand
from src.application.commands.user.delete_user_command import DeleteUserCommand
from src.application.commands.user.update_user_accessibility_command import (
    UpdateUserAccessibilityCommand,
)
from src.application.commands.user.update_user_command import UpdateUserCommand
from src.application.commands.user.update_user_status_command import UpdateUserStatusCommand
from src.application.commands.view.add_view_to_role_command import AddViewToRoleCommand
from src.application.commands.view.create_view_command import CreateViewCommand
from src.application.commands.view.delete_view_command import DeleteViewCommand
from src.application.commands.view.update_view_command import UpdateViewCommand

# --- Project Command
from src.application.commands.project.create_project_command import CreateProjectCommand
from src.application.commands.project.update_project_command import UpdateProjectCommand
from src.application.commands.project.delete_project_command import DeleteProjectCommand
from src.application.commands.project.delete_any_projects_command import DeleteAnyProjectsCommand

# --- Line Command
from src.application.commands.line.create_line_command import CreateLineCommand
from src.application.commands.line.update_line_command import UpdateLineCommand
from src.application.commands.line.delete_line_command import DeleteLineCommand
from src.application.commands.line.delete_any_lines_command import DeleteAnyLinesCommand

# --- Workorder Command
from src.application.commands.workorder.create_workorder_command import CreateWorkorderCommand
from src.application.commands.workorder.update_workorder_command import UpdateWorkorderCommand
from src.application.commands.workorder.delete_workorder_command import DeleteWorkorderCommand
from src.application.commands.workorder.delete_any_workorders_command import (
    DeleteAnyWorkordersCommand,
)

# --- Line Process Command
from src.application.commands.line_process.create_line_process_command import (
    CreateLineProcessCommand,
)
from src.application.commands.line_process.update_line_process_command import (
    UpdateLineProcessCommand,
)
from src.application.commands.line_process.delete_line_process_command import (
    DeleteLineProcessCommand,
)
from src.application.commands.line_process.delete_any_line_processes_command import (
    DeleteAnyLineProcessesCommand,
)

# --- Joborder Command
from src.application.commands.joborder.create_joborder_command import CreateJobOrderCommand
from src.application.commands.joborder.update_joborder_command import UpdateJobOrderCommand
from src.application.commands.joborder.delete_joborder_command import DeleteJobOrderCommand
from src.application.commands.joborder.delete_any_joborders_command import (
    DeleteAnyJobOrdersCommand,
)

# --- Line Owner Command
from src.application.commands.line_owner.create_line_owner_command import CreateLineOwnerCommand
from src.application.commands.line_owner.update_line_owner_command import UpdateLineOwnerCommand
from src.application.commands.line_owner.delete_line_owner_command import DeleteLineOwnerCommand
from src.application.commands.line_owner.delete_any_line_owners_command import (
    DeleteAnyLineOwnersCommand,
)

# --- Output Command
from src.application.commands.output.create_output_command import CreateOutputCommand
from src.application.commands.output.update_output_command import UpdateOutputCommand
from src.application.commands.output.delete_output_command import DeleteOutputCommand
from src.application.commands.output.delete_any_outputs_command import DeleteAnyOutputsCommand

# --------------------------------------
#         HANDLERS REGISTRATION
# --------------------------------------

# --- Asset Handlers
from src.application.handlers.asset.create_asset_handler import CreateAssetHandler
from src.application.handlers.asset.delete_asset_handler import DeleteAssetHandler
from src.application.handlers.asset.update_asset_handler import UpdateAssetHandler
from src.application.handlers.customer.create_customer_handler import CreateCustomerHandler
from src.application.handlers.customer.delete_any_customers_handler import (
    DeleteAnyCustomerHandler,
)

# --- Customer Handlers
from src.application.handlers.customer.delete_customer_handler import DeleteCustomerHandler
from src.application.handlers.customer.get_customer_handler import GetCustomerHandler
from src.application.handlers.customer.get_customers_handler import GetCustomersHandler
from src.application.handlers.customer.update_customer_handler import UpdateCustomerHandler

# --- Defection Handlers
from src.application.handlers.defection_info.create_defection_info_handler import (
    CreateDefectionInfoHandler,
)
from src.application.handlers.defection_info.delete_any_defection_info_handler import (
    DeleteAnyDefectionInfoInfoHandler,
)
from src.application.handlers.defection_info.delete_defection_info_handler import (
    DeleteDefectionInfoHandler,
)
from src.application.handlers.defection_info.get_defection_info_handler import (
    GetDefectionInfoHandler,
)
from src.application.handlers.defection_info.get_defection_infos_handler import (
    GetDefectionInfosHandler,
)
from src.application.handlers.defection_info.update_defection_info_handler import (
    UpdateDefectionInfoHandler,
)

# --- Downtime Handlers
from src.application.handlers.downtime_info.create_downtime_info_handler import (
    CreateDowntimeInfoHandler,
)
from src.application.handlers.downtime_info.delete_any_downtime_infos_handler import (
    DeleteAnyDowntimeInfoHandler,
)
from src.application.handlers.downtime_info.delete_downtime_info_handler import (
    DeleteDowntimeInfoHandler,
)
from src.application.handlers.downtime_info.get_downtime_info_handler import GetDowtimeInfoHandler
from src.application.handlers.downtime_info.get_downtime_infos_handler import (
    GetDowntimeInfosHandler,
)
from src.application.handlers.downtime_info.update_downtinme_info_handler import (
    UpdateDowntimeInfoHandler,
)

# --- Location Handlers
from src.application.handlers.location.create_location_handler import CreateLocationHandler
from src.application.handlers.location.delete_any_locations_handler import (
    DeleteAnyLocationsHandler,
)
from src.application.handlers.location.delete_location_handler import DeleteLocationHandler
from src.application.handlers.location.get_location_handler import GetLocationHandler
from src.application.handlers.location.get_locations_handler import GetLocationsHandler
from src.application.handlers.location.update_location_handler import UpdateLocationHandler

# --- Permission Handlers
from src.application.handlers.permission.create_permission_handler import CreatePermissionHandler
from src.application.handlers.permission.delete_any_permissions_handler import (
    DeleteAnyPermissionsHandler,
)
from src.application.handlers.permission.delete_permission_handler import DeletePermissionHandler
from src.application.handlers.permission.get_permissions_handler import GetPermissionsHandler

# --- Process Handlers
from src.application.handlers.process.create_process_handler import CreateProcessHandler
from src.application.handlers.process.delete_any_processes_handler import (
    DeleteAnyProcessesHandler,
)
from src.application.handlers.process.delete_process_handler import DeleteProcessHandler
from src.application.handlers.process.get_process_handler import GetProcessHandler
from src.application.handlers.process.get_processes_handler import GetProcessesHandler
from src.application.handlers.process.update_process_handler import UpdateProcessHandler
from src.application.handlers.role.add_permissions_to_role_handler import (
    AddPermissionsToRoleHandler,
)

# --- Role Handlers
from src.application.handlers.role.create_role_handler import CreateRoleHandler
from src.application.handlers.role.delete_any_roles_handler import DeleteAnyRolesHandler
from src.application.handlers.role.delete_role_handler import DeleteRoleHandler
from src.application.handlers.role.get_role_handler import GetRoleHandler
from src.application.handlers.role.get_roles_handler import GetRolesHandler
from src.application.handlers.role.get_roles_users_handler import GetRolesUsersHandler
from src.application.handlers.role.remove_permissions_from_role_handler import (
    RemovePermissionsFromRoleHandler,
)
from src.application.handlers.role.update_role_handler import UpdateRoleHandler
from src.application.handlers.system_access.add_role_to_user_handler import AddRoleToUserHandler
from src.application.handlers.system_access.get_user_link_to_role_handler import (
    GetUserLinkToRoleHandler,
)
from src.application.handlers.system_access.get_users_link_to_role_handler import (
    GetUsersLinkToRoleHandler,
)
from src.application.handlers.system_access.unlink_role_from_user_handler import (
    UnlinkRoleFromUserHandler,
)
from src.application.handlers.system_access.update_role_to_user_handler import (
    UpdateRoleToUserHandler,
)

# --- User Handlers
from src.application.handlers.user.create_user_handler import CreateUserHandler
from src.application.handlers.user.delete_any_users_handler import DeleteAnyUsersHandler
from src.application.handlers.user.delete_user_handler import DeleteUserHandler
from src.application.handlers.user.get_user_handler import GetUserHandler
from src.application.handlers.user.get_users_handler import GetUsersHandler
from src.application.handlers.user.update_user_accessibility_command import (
    UpdateUserAccessibilityHandler,
)
from src.application.handlers.user.update_user_handler import UpdateUserHandler
from src.application.handlers.user.update_user_status_handler import UpdateUserStatusHandler

# --- Project Handlers
from src.application.handlers.project.create_project_handler import CreateProjectHandler
from src.application.handlers.project.update_project_handler import UpdateProjectHandler
from src.application.handlers.project.delete_project_handler import DeleteProjectHandler
from src.application.handlers.project.delete_any_projects_handler import DeleteAnyProjectsHandler
from src.application.handlers.project.get_project_handler import GetProjectHandler
from src.application.handlers.project.get_projects_handler import GetProjectsHandler

# --- Line Handlers
from src.application.handlers.line.create_line_handler import CreateLineHandler
from src.application.handlers.line.update_line_handler import UpdateLineHandler
from src.application.handlers.line.delete_line_handler import DeleteLineHandler
from src.application.handlers.line.delete_any_lines_handler import DeleteAnyLinesHandler
from src.application.handlers.line.get_line_handler import GetLineHandler
from src.application.handlers.line.get_lines_handler import GetLinesHandler

# --- Line Process Handlers
from src.application.handlers.line_process.create_line_process_handler import (
    CreateLineProcessHandler,
)
from src.application.handlers.line_process.update_line_process_handler import (
    UpdateLineProcessHandler,
)
from src.application.handlers.line_process.delete_line_process_handler import (
    DeleteLineProcessHandler,
)
from src.application.handlers.line_process.delete_any_line_processes_handler import (
    DeleteAnyLineProcessesProcessHandler,
)
from src.application.handlers.line_process.get_line_process_handler import GetLineProcessHandler
from src.application.handlers.line_process.get_line_processes_handler import (
    GetLineProcessesHandler,
)

# --- Line Owner Handlers
from src.application.handlers.line_owner.create_line_owner_handler import CreateLineOwnerHandler
from src.application.handlers.line_owner.update_line_owner_handler import UpdateLineOwnerHandler
from src.application.handlers.line_owner.delete_line_owner_handler import DeleteLineOwnerHandler
from src.application.handlers.line_owner.delete_any_line_owners_handler import (
    DeleteAnyLineOwnersHandler,
)
from src.application.handlers.line_owner.get_line_owner_handler import GetLineOwnerHandler
from src.application.handlers.line_owner.get_line_owners_handler import GetLineOwnersHandler

# --- Workorder Handlers
from src.application.handlers.workorder.create_workorder_handler import CreateWorkOrderHandler
from src.application.handlers.workorder.update_workorder_handler import UpdateWorkorderHandler
from src.application.handlers.workorder.delete_workorder_handler import DeleteWorkorderHandler
from src.application.handlers.workorder.delete_any_workorders_handler import DeleteAnyWorkOrders
from src.application.handlers.workorder.get_workorder_handler import GetWorkorderHandler
from src.application.handlers.workorder.get_workorders_handler import GetWorkordersHandler

# --- Joborder Handlers
from src.application.handlers.joborder.creata_joborder_handler import CreateJobOrderHandler
from src.application.handlers.joborder.update_joborder_handler import UpdateJobOrderHandler
from src.application.handlers.joborder.delete_joborder_handler import DeleteJobOrderHandler
from src.application.handlers.joborder.delete_any_joborders_handler import (
    DeleteAnyJobOrdersHandler,
)
from src.application.handlers.joborder.get_joborder_handler import GetJobOrderHandler
from src.application.handlers.joborder.get_joborders_handler import GetJobOrdersHandler

# --- Output Handlers
from src.application.handlers.output.create_output_handler import CreateOutputHandler
from src.application.handlers.output.update_output_handler import UpdateOutputHandler
from src.application.handlers.output.delete_output_handler import DeleteOutputHandler
from src.application.handlers.output.delete_any_outputs_handler import DeleteAnyOutputsHandler
from src.application.handlers.output.get_output_handler import GetOutputHandler
from src.application.handlers.output.get_outputs_handler import GetOutputsHandler

# --- View Handlers
from src.application.handlers.view.create_view_handler import CreateViewHandler
from src.application.handlers.view.add_menu_to_role_handler import AddViewToRoleHandler
from src.application.handlers.view.delete_view_handler import DeleteViewHandler
from src.application.handlers.view.get_views_handler import GetViewsHandler
from src.application.handlers.view.get_views_roles_handler import GetViewsRolesHandler
from src.application.handlers.view.update_view_handler import UpdateViewHandler

# --------------------------------------
#         QUERIES REGISTRATION
# --------------------------------------
# --- Customer Queries
from src.application.queries.customer.get_customer_query import GetCustomerQuery
from src.application.queries.customer.get_customers_query import GetCustomersQuery

# --- Defection Queries
from src.application.queries.defection_info.get_defection_info_query import GetDefectionInfoQuery
from src.application.queries.defection_info.get_defection_infos_query import (
    GetDefectionInfosQuery,
)

# --- Downtime Queries
from src.application.queries.downtime_info.get_downtime_info_query import GetDowntimeInfoQuery
from src.application.queries.downtime_info.get_downtime_infos_query import GetDowntimeInfosQuery

# --- Location Queries
from src.application.queries.location.get_location_query import GetLocationQuery
from src.application.queries.location.get_locations_query import GetLocationsQuery

# --- Permission Queries
from src.application.queries.permission.get_permissions_query import GetPermissionsQuery

# --- Process Queries
from src.application.queries.process.get_process_query import GetProcessQuery
from src.application.queries.process.get_processes_query import GetProcessesQuery

# --- Role Queries
from src.application.queries.role.get_role_query import GetRoleQuery
from src.application.queries.role.get_roles_query import GetRolesQuery
from src.application.queries.role.get_roles_users_query import GetRolesUsersQuery
from src.application.queries.system_access.get_user_link_to_role_query import (
    GetUserLinkToRoleQuery,
)
from src.application.queries.system_access.get_users_link_to_role_query import (
    GetUsersLinkToRoleQuery,
)

# --- User Queries
from src.application.queries.user.get_user_query import GetUserQuery
from src.application.queries.user.get_users_query import GetUsersQuery

# --- View Queries
from src.application.queries.view.get_views_query import GetViewsQuery
from src.application.queries.view.get_views_roles_query import GetViewsRolesQuery

# --- Project Queries
from src.application.queries.project.get_project_query import GetProjectQuery
from src.application.queries.project.get_projects_query import GetProjectsQuery

# --- Line Queries
from src.application.queries.line.get_line_query import GetLineQuery
from src.application.queries.line.get_lines_query import GetLinesQuery

# --- Line Process Queries
from src.application.queries.line_process.get_line_process_query import GetLineProcessQuery
from src.application.queries.line_process.get_line_processes_query import GetLineProcessesQuery

# --- Line Owner Queries
from src.application.queries.line_owner.get_line_owner_query import GetLineOwnerQuery
from src.application.queries.line_owner.get_line_owners_query import GetLineOwnersQuery

# --- Workorder Queries
from src.application.queries.workorder.get_workorder_query import GetWorkorderQuery
from src.application.queries.workorder.get_workorders_query import GetWorkordersQuery

# --- Joborder Queries
from src.application.queries.joborder.get_joborder_query import GetJobOrderQuery
from src.application.queries.joborder.get_joborders_query import GetJobOrdersQuery

# --- Output Queries
from src.application.queries.output.get_output_query import GetOutputQuery
from src.application.queries.output.get_outputs_query import GetOutputsQuery

# --------------------------------------
#         REGISTRY CQUS IOC
# --------------------------------------
from src.domain.registry.dependency_sentimen_type import Registration

type RegisterApplicationCQType = dict[type, Registration]


def register_application_cqs() -> RegisterApplicationCQType:
    return {
        # Process
        CreateProcessCommand: Registration(CreateProcessHandler),
        UpdateProcessCommand: Registration(UpdateProcessHandler),
        DeleteProcessCommand: Registration(DeleteProcessHandler),
        DeleteAnyProcessesCommand: Registration(DeleteAnyProcessesHandler),
        GetProcessesQuery: Registration(GetProcessesHandler),
        GetProcessQuery: Registration(GetProcessHandler),
        # Asset
        CreateAssetCommand: Registration(CreateAssetHandler),
        UpdateAssetCommand: Registration(UpdateAssetHandler),
        DeleteAssetCommand: Registration(DeleteAssetHandler),
        # Permission
        CreatePermissionCommand: Registration(CreatePermissionHandler),
        GetPermissionsQuery: Registration(GetPermissionsHandler),
        DeletePermissionCommand: Registration(DeletePermissionHandler),
        DeleteAnyPermissionsCommand: Registration(DeleteAnyPermissionsHandler),
        # Role
        CreateRoleCommand: Registration(CreateRoleHandler),
        UpdateRoleCommand: Registration(UpdateRoleHandler),
        DeleteRoleCommand: Registration(DeleteRoleHandler),
        DeleteAnyRolesCommand: Registration(DeleteAnyRolesHandler),
        AddPermissionsToRoleCommand: Registration(AddPermissionsToRoleHandler),
        RemovePermissionsToRoleCommand: Registration(RemovePermissionsFromRoleHandler),
        GetRoleQuery: Registration(GetRoleHandler),
        GetRolesQuery: Registration(GetRolesHandler),
        GetRolesUsersQuery: Registration(GetRolesUsersHandler),
        # View
        AddViewToRoleCommand: Registration(AddViewToRoleHandler),
        CreateViewCommand: Registration(CreateViewHandler),
        DeleteViewCommand: Registration(DeleteViewHandler),
        UpdateViewCommand: Registration(UpdateViewHandler),
        GetViewsQuery: Registration(GetViewsHandler),
        GetViewsRolesQuery: Registration(GetViewsRolesHandler),
        # User
        CreateUserCommmand: Registration(CreateUserHandler),
        UpdateUserCommand: Registration(UpdateUserHandler),
        DeleteUserCommand: Registration(DeleteUserHandler),
        DeleteAnyUsersCommand: Registration(DeleteAnyUsersHandler),
        UpdateUserStatusCommand: Registration(UpdateUserStatusHandler),
        UpdateUserAccessibilityCommand: Registration(UpdateUserAccessibilityHandler),
        GetUserQuery: Registration(GetUserHandler),
        GetUsersQuery: Registration(GetUsersHandler),
        AddRoleToUserCommand: Registration(AddRoleToUserHandler),
        UnlinkRoleFromUserCommand: Registration(UnlinkRoleFromUserHandler),
        UpdateRoleToUserCommand: Registration(UpdateRoleToUserHandler),
        GetUserLinkToRoleQuery: Registration(GetUserLinkToRoleHandler),
        GetUsersLinkToRoleQuery: Registration(GetUsersLinkToRoleHandler),
        # Customer
        CreateCustomerCommand: Registration(CreateCustomerHandler),
        DeleteAnyCustomerCommand: Registration(DeleteAnyCustomerHandler),
        DeleteCustomerCommand: Registration(DeleteCustomerHandler),
        UpdateCustomerCommand: Registration(UpdateCustomerHandler),
        GetCustomerQuery: Registration(GetCustomerHandler),
        GetCustomersQuery: Registration(GetCustomersHandler),
        # Downtime
        CreatDowtimeInfoCommand: Registration(CreateDowntimeInfoHandler),
        DeleteAnyDowntimeInfosCommand: Registration(DeleteAnyDowntimeInfoHandler),
        DeleteDowntimeInfoCommand: Registration(DeleteDowntimeInfoHandler),
        UpdateDowtimeInfoCommand: Registration(UpdateDowntimeInfoHandler),
        GetDowntimeInfoQuery: Registration(GetDowtimeInfoHandler),
        GetDowntimeInfosQuery: Registration(GetDowntimeInfosHandler),
        # Defection
        CreateDefectionInfoCommand: Registration(CreateDefectionInfoHandler),
        DeleteAnyDefectionInfosCommand: Registration(DeleteAnyDefectionInfoInfoHandler),
        DeleteDefectionInfoCommand: Registration(DeleteDefectionInfoHandler),
        UpdateDefectionInfoCommand: Registration(UpdateDefectionInfoHandler),
        GetDefectionInfosQuery: Registration(GetDefectionInfosHandler),
        GetDefectionInfoQuery: Registration(GetDefectionInfoHandler),
        # Location
        DeleteAnyLocationsCommand: Registration(DeleteAnyLocationsHandler),
        CreateLocationCommand: Registration(CreateLocationHandler),
        DeleteLocationCommand: Registration(DeleteLocationHandler),
        UpdateLocationCommand: Registration(UpdateLocationHandler),
        GetLocationQuery: Registration(GetLocationHandler),
        GetLocationsQuery: Registration(GetLocationsHandler),
        # Project
        CreateProjectCommand: Registration(CreateProjectHandler),
        UpdateProjectCommand: Registration(UpdateProjectHandler),
        DeleteProjectCommand: Registration(DeleteProjectHandler),
        DeleteAnyProjectsCommand: Registration(DeleteAnyProjectsHandler),
        GetProjectQuery: Registration(GetProjectHandler),
        GetProjectsQuery: Registration(GetProjectsHandler),
        # Line
        CreateLineCommand: Registration(CreateLineHandler),
        UpdateLineCommand: Registration(UpdateLineHandler),
        DeleteLineCommand: Registration(DeleteLineHandler),
        DeleteAnyLinesCommand: Registration(DeleteAnyLinesHandler),
        GetLineQuery: Registration(GetLineHandler),
        GetLinesQuery: Registration(GetLinesHandler),
        # Line Process
        CreateLineProcessCommand: Registration(CreateLineProcessHandler),
        UpdateLineProcessCommand: Registration(UpdateLineProcessHandler),
        DeleteLineProcessCommand: Registration(DeleteLineProcessHandler),
        DeleteAnyLineProcessesCommand: Registration(DeleteAnyLineProcessesProcessHandler),
        GetLineProcessQuery: Registration(GetLineProcessHandler),
        GetLineProcessesQuery: Registration(GetLineProcessesHandler),
        # Line Owner
        CreateLineOwnerCommand: Registration(CreateLineOwnerHandler),
        UpdateLineOwnerCommand: Registration(UpdateLineOwnerHandler),
        DeleteLineOwnerCommand: Registration(DeleteLineOwnerHandler),
        DeleteAnyLineOwnersCommand: Registration(DeleteAnyLineOwnersHandler),
        GetLineOwnerQuery: Registration(GetLineOwnerHandler),
        GetLineOwnersQuery: Registration(GetLineOwnersHandler),
        # Workorder
        CreateWorkorderCommand: Registration(CreateWorkOrderHandler),
        UpdateWorkorderCommand: Registration(UpdateWorkorderHandler),
        DeleteWorkorderCommand: Registration(DeleteWorkorderHandler),
        DeleteAnyWorkordersCommand: Registration(DeleteAnyWorkOrders),
        GetWorkorderQuery: Registration(GetWorkorderHandler),
        GetWorkordersQuery: Registration(GetWorkordersHandler),
        # Joborder
        CreateJobOrderCommand: Registration(CreateJobOrderHandler),
        UpdateJobOrderCommand: Registration(UpdateJobOrderHandler),
        DeleteJobOrderCommand: Registration(DeleteJobOrderHandler),
        DeleteAnyJobOrdersCommand: Registration(DeleteAnyJobOrdersHandler),
        GetJobOrderQuery: Registration(GetJobOrderHandler),
        GetJobOrdersQuery: Registration(GetJobOrdersHandler),
        # Output
        CreateOutputCommand: Registration(CreateOutputHandler),
        UpdateOutputCommand: Registration(UpdateOutputHandler),
        DeleteOutputCommand: Registration(DeleteOutputHandler),
        DeleteAnyOutputsCommand: Registration(DeleteAnyOutputsHandler),
        GetOutputQuery: Registration(GetOutputHandler),
        GetOutputsQuery: Registration(GetOutputsHandler),
    }
