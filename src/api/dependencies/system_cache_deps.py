from typing import Annotated

from fastapi import BackgroundTasks, Depends

from src.api.dependencies.cache_deps import CacheManagerDeps, RedisClientDeps
from src.api.dependencies.database_deps import AlchemySessionDeps
from src.domain.services.system_cache_service import SystemCacheService


# System cache dependency
def get_system_cache(
    async_session: AlchemySessionDeps,
    redis: RedisClientDeps,
    cache_manager: CacheManagerDeps,
    backgroundTask: BackgroundTasks,
):
    system_cache = SystemCacheService(
        async_session=async_session,
        redis=redis,
        cache_manager=cache_manager,
        backgroundTask=backgroundTask,
    )
    return system_cache


SystemCacheDeps = Annotated[SystemCacheService, Depends(get_system_cache)]
