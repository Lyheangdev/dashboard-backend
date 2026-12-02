from logging.config import fileConfig  # noqa: I001

from sqlalchemy import engine_from_config, pool

from alembic import context
from src.infrastructure.database.connection import BaseModel

from src.infrastructure.models.line.line_model import LineModel
from src.infrastructure.models.permission.permission_model import PermissionModel
from src.infrastructure.models.role.role_model import RoleModel
from src.infrastructure.models.junctions.role_permission_model import role_permission_model
from src.infrastructure.models.user.user_model import UserModel
from src.infrastructure.models.junctions.user_role_model import user_role_model
from src.infrastructure.models.asset.asset_model import AssetModel
from src.infrastructure.models.auditing.auditing_model import AuditingModel
from src.infrastructure.models.view.view_model import ViewModel
from src.infrastructure.models.junctions.role_view_model import role_view_model
from src.infrastructure.models.process.process_model import ProcessModel
from src.infrastructure.models.line_process.line_process_model import LineProcessModel
from src.infrastructure.models.line_owner.line_owner_model import LineOwnerModel
from src.infrastructure.models.downtime_info.downtime_info_model import DowntimeInfoModel

from src.infrastructure.models.defection_info.defection_info_model import DefectionInfoModel
from src.infrastructure.models.location.location_model import LocationModel

from src.infrastructure.models.joborder.joborder_model import JoborderModel
from src.infrastructure.models.workorder.workorder_model import WorkorderModel
from src.infrastructure.models.project.project_model import ProjectModel
from src.infrastructure.models.customer.customer_model import CustomerModel

from src.infrastructure.models.output.output_model import OutputModel

# this is the Alembic Config object, which provides
# access to the values within the .ini file in use.
config = context.config

# Interpret the config file for Python logging.
# This line sets up loggers basically.
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# add your model's MetaData object here
# for 'autogenerate' support
# from myapp import mymodel
# target_metadata = mymodel.Base.metadata
target_metadata = BaseModel.metadata

# other values from the config, defined by the needs of env.py,
# can be acquired:
# my_important_option = config.get_main_option("my_important_option")
# ... etc.


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode.

    This configures the context with just a URL
    and not an Engine, though an Engine is acceptable
    here as well.  By skipping the Engine creation
    we don't even need a DBAPI to be available.

    Calls to context.execute() here emit the given string to the
    script output.

    """
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode.

    In this scenario we need to create an Engine
    and associate a connection with the context.

    """
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
