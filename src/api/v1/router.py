from fastapi import APIRouter

# Merge endpoints to the root prefix
from src.api.v1.endpoints import (
    asset_endpoint,
    auth_endpoint,
    cache_endpoint,
    config_endpoint,
    customer_endpoint,
    defection_info_endpoint,
    downtime_info_endpoint,
    joborder_endpoint,
    line_endpoint,
    line_owner_endpoint,
    line_process_endpoint,
    location_endpoint,
    output_endpoint,
    permission_endpoint,
    process_endpoint,
    project_endpoint,
    realtime_endpoint,
    role_endpoint,
    stats_endpoint,
    system_access_endpoint,
    user_endpoint,
    view_endpoint,
    workorder_endpoint,
)

router = APIRouter(prefix="/api/v1")
router.include_router(router=realtime_endpoint.router)
router.include_router(router=auth_endpoint.router)
router.include_router(router=cache_endpoint.router)
router.include_router(router=process_endpoint.router)
router.include_router(router=asset_endpoint.router)
router.include_router(router=permission_endpoint.router)
router.include_router(router=role_endpoint.router)
router.include_router(router=view_endpoint.router)
router.include_router(router=user_endpoint.router)
router.include_router(router=system_access_endpoint.router)
router.include_router(router=customer_endpoint.router)
router.include_router(router=downtime_info_endpoint.router)
router.include_router(router=defection_info_endpoint.router)
router.include_router(router=location_endpoint.router)
router.include_router(router=project_endpoint.router)
router.include_router(router=line_endpoint.router)
router.include_router(router=line_process_endpoint.router)
router.include_router(router=line_owner_endpoint.router)
router.include_router(router=workorder_endpoint.router)
router.include_router(router=joborder_endpoint.router)
router.include_router(router=output_endpoint.router)
router.include_router(router=config_endpoint.router)
router.include_router(router=stats_endpoint.router)
