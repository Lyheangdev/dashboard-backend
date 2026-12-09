from fastapi import APIRouter

from src.api.dependencies.cache_deps import CacheManagerDeps, RedisClientDeps
from src.api.dependencies.database_deps import AlchemySessionDeps
from src.domain.dtos.config.config_dtos import OutputConfigDto
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.enums.endpoint_tag_enum import EApiTag
from src.domain.services.config_service import ConfigService
from src.infrastructure.logging.config import get_logger

logger = get_logger("Config Resource")
router = APIRouter(prefix="/admin/config", tags=[EApiTag.CONFIG])


@router.get("/output", response_model=ApiSingletonResponse[OutputConfigDto], name="Output Config")
async def get_config(
    async_session: AlchemySessionDeps, redis: RedisClientDeps, cache_manager: CacheManagerDeps
):
    config = ConfigService(async_session=async_session, cache_manager=cache_manager, redis=redis)
    return await config.getOutputConfigs()
