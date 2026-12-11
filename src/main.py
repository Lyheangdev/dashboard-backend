from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request, status
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from starlette.exceptions import HTTPException as StarletteException

# @! SECURITY
from src.api.dependencies.security_rate_limit_deps import GlobalRateLimiterDeps

# @! SYSTEM ROUTE REGISTRATION
from src.api.v1.router import router as rootRouter
from src.domain.dtos.response_dtos import ApiError, ApiSingletonResponse

# @! IOC container registry
from src.domain.registry.command_query_registry import register_application_cqs
from src.domain.registry.dependency_registry import register_application_dependencies
from src.domain.registry.ioc_container import load_ioc_container
from src.domain.utils.cache.redis_helper import CacheManager

# @! CORE SERVICES
from src.infrastructure.cache.connection import RedisConnector
from src.infrastructure.config.settings import settings
from src.infrastructure.database.connection import PostGresConnector
from src.infrastructure.logging.config import get_logger, setup_logging, shut_down_logging

# @! MIDDLEWARE
from src.infrastructure.middlewares.log_context_middleware import LogContextMiddleware

# @! DONT' REMOVE THIS IMPORT EVEN THOUGH IT DOESN'T USE
from src.infrastructure.models.asset.asset_model import AssetModel
from src.infrastructure.models.auditing.auditing_model import AuditingModel
from src.infrastructure.models.customer.customer_model import CustomerModel
from src.infrastructure.models.defection_info.defection_info_model import DefectionInfoModel
from src.infrastructure.models.downtime_info.downtime_info_model import DowntimeInfoModel
from src.infrastructure.models.joborder.joborder_model import JoborderModel
from src.infrastructure.models.junctions.role_permission_model import role_permission_model
from src.infrastructure.models.junctions.role_view_model import role_view_model
from src.infrastructure.models.junctions.user_role_model import user_role_model
from src.infrastructure.models.line.line_model import LineModel
from src.infrastructure.models.line_owner.line_owner_model import LineOwnerModel
from src.infrastructure.models.line_process.line_process_model import LineProcessModel
from src.infrastructure.models.location.location_model import LocationModel
from src.infrastructure.models.output.output_model import OutputModel
from src.infrastructure.models.permission.permission_model import PermissionModel
from src.infrastructure.models.process.process_model import ProcessModel
from src.infrastructure.models.project.project_model import ProjectModel
from src.infrastructure.models.role.role_model import RoleModel
from src.infrastructure.models.user.user_model import UserModel
from src.infrastructure.models.view.view_model import ViewModel
from src.infrastructure.models.workorder.workorder_model import WorkorderModel
from src.infrastructure.schedules.schedule import start_scheduler, stop_scheduler

SERVE_PATH = Path(__file__).resolve().parent.parent / "assets"
SERVE_PATH.mkdir(parents=True, exist_ok=True)

logger = get_logger("Main")


@asynccontextmanager
async def preConfiguration(app: FastAPI):
    # *-- initialize log
    mode = "development" if settings.MODE == "development" else "production"
    setup_logging(mode=mode)

    # *-- initialize database
    alchemy_instance = PostGresConnector()
    await alchemy_instance.initilizeConnection()
    app.state.alchemy_instance = alchemy_instance

    # *-- initialize redis
    redis_instance = RedisConnector()
    app.state.redis_instance = redis_instance
    await redis_instance.initRedisConnection()

    # *-- initialize cache manager
    cache_manager = CacheManager()
    app.state.cache_manager = cache_manager

    # *-- initialize IOC container
    cq_registry = register_application_cqs()
    dependencies_registry = register_application_dependencies()
    ioc_container_plan = load_ioc_container(
        commands_queries_registry=cq_registry, denpencies_registry=dependencies_registry
    )

    app.state.cq_registry = cq_registry
    app.state.dependencies_registry = dependencies_registry
    app.state.ioc_container_plan = ioc_container_plan

    # --- Register scheduler
    start_scheduler(redis=redis_instance.redis_client)

    logger.info(msg="🏁 Production Dashboard System Up and Running.")

    yield

    #! REALEASE RESOURCE & CLEAN UP
    await alchemy_instance.releaseAlchemyInstance()
    await redis_instance.releaseRedisClient()
    stop_scheduler()

    logger.info("🔚 Application Stop.")
    shut_down_logging()


# *-- OPEN API DESCRIPTION
description = """
Smart dashboard API integration. 🚀

### Contact Information

-----

**Site:**   &nbsp;&nbsp;SVI (AEC) Company Limited

**Department:**   &nbsp;&nbsp;Management Information System (MIS)

**Person In Charge:**   &nbsp;&nbsp;lyheang.pic@svi-aec.com

**Position:**   &nbsp;&nbsp; IT Web Developer

----
"""

app = FastAPI(
    lifespan=preConfiguration,
    dependencies=[GlobalRateLimiterDeps],
    title="SVI(AEC) 面板API接口集成文档",
    version="1.0.0",
    description=description,
    contact={
        "Site": "SVI (AEC) Company Limited",
        "Department": "Management Information System (MIS)",
        "PIC": "lyheang.pic@svi-aec.com",
        "Pos": "IT Web Developer",
    },
)

app.mount(path="/assets", app=StaticFiles(directory=SERVE_PATH), name="assets")
app.add_middleware(LogContextMiddleware)


@app.exception_handler(IntegrityError)
async def handle_integrity_error(
    _: Request,
    exc: IntegrityError,
):
    original_error = exc.orig

    constraint_name = getattr(original_error, "constraint_name", None)
    sqlstate = getattr(original_error, "sqlstate", None)

    error_messages = {
        "23505": "A record with this value already exists.",
        "23503": "The referenced record does not exist or is still being referenced.",
        "23502": "A required database field cannot be null.",
        "23514": "The submitted data violates a database check constraint.",
    }

    message = error_messages.get(
        sqlstate,
        "The operation violates a database constraint.",
    )

    logger.exception(
        "🔥 PostgreSQL Integrity Error | SQLSTATE=%s | Constraint=%s",
        sqlstate,
        constraint_name,
    )

    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content=ApiSingletonResponse(
            status="failed",
            message="Database integrity violation!",
            error=ApiError(
                code="INTEGRITY_ERROR",
                message=message,
                details="Please check the submitted data.",
            ),
            data=None,
        ).model_dump(),
    )


@app.exception_handler(SQLAlchemyError)
async def handlePostGresSQLServerException(__: Request, exc: SQLAlchemyError):
    logger.exception("🔥 Database error, please check!")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=ApiSingletonResponse(
            status="failed",
            message="Opps, something went wrong with database !",
            error=ApiError(
                code=exc.code,
                message="The operation with database causes an error, global exception_handler !",
                details="Something went wrong with database query or connection!",
            ),
            data=None,
        ).model_dump(),
    )


@app.exception_handler(RequestValidationError)
async def handleRequestValidationException(__: Request, exc: RequestValidationError):
    logger.error("💥 Validation error!")
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content=jsonable_encoder(
            ApiSingletonResponse(
                status="failed",
                message="Validation error!",
                error=ApiError(
                    code="ERROR VALIDATION",
                    message="Your data is validated failed!",
                    details=exc.errors(),
                ),
                data=None,
            ).model_dump()
        ),
    )


@app.exception_handler(StarletteException)
async def handleHttpException(__: Request, exc: StarletteException):
    if_server_error = f"{exc.status_code}".startswith("5")

    if if_server_error:
        logger.exception(exc.detail)
    else:
        logger.error(exc.detail)

    if "duplicate" in f"{exc.detail}":
        return JSONResponse(
            status_code=exc.status_code,
            content=ApiSingletonResponse(
                status="failed",
                message="Something went wrong!",
                error=ApiError(code=str(exc.status_code), message=exc.detail, details=None),
                data=None,
            ).model_dump(),
        )

    else:
        return JSONResponse(
            status_code=exc.status_code,
            content=ApiSingletonResponse(
                status="failed",
                message="Http error exception!",
                error=ApiError(code=str(exc.status_code), message=str(exc.detail), details=None),
                data=None,
            ).model_dump(),
        )


#! CORS CONFIGURATION
allowed_origins = settings.ALLOW_ORIGINS

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

#! ATTACHE ROUTE TO APP
app.include_router(router=rootRouter)
