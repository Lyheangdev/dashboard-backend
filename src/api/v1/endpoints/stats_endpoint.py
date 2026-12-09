from fastapi import APIRouter

from src.api.dependencies.cache_deps import CacheManagerDeps, RedisClientDeps
from src.api.dependencies.database_deps import AlchemySessionDeps
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.dtos.stats.stats_dtos import GeneralStatsTotalDto
from src.domain.enums.endpoint_tag_enum import EApiTag
from src.domain.services.stats_service import StatsService
from src.infrastructure.logging.config import get_logger

logger = get_logger("Stats Resource")
router = APIRouter(prefix="/admin/stats", tags=[EApiTag.STATS])


@router.get(
    "/general", response_model=ApiSingletonResponse[GeneralStatsTotalDto], name="General stats"
)
async def get_general_stats(
    async_session: AlchemySessionDeps, redis: RedisClientDeps, cache_manager: CacheManagerDeps
):
    stats_svs = StatsService(
        async_session=async_session, cache_manager=cache_manager, redis=redis
    )
    return await stats_svs.get_general_stats_total()
