from fastapi import APIRouter

# Merge endpoints to the root prefix
from src.api.v1.endpoints import (
    asset_endpoint,
    auth_endpoint,
    cache_endpoint,
    permission_endpoint,
    process_endpoint,
    role_endpoint,
    view_endpoint,
)

router = APIRouter(prefix="/api/v1")
router.include_router(router=auth_endpoint.router)
router.include_router(router=cache_endpoint.router)
router.include_router(router=process_endpoint.router)
router.include_router(router=asset_endpoint.router)
router.include_router(router=permission_endpoint.router)
router.include_router(router=role_endpoint.router)
router.include_router(router=view_endpoint.router)
