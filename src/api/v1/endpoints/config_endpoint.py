from typing import Annotated

from fastapi import APIRouter, Query

from src.api.dependencies.cache_deps import CacheManagerDeps, RedisClientDeps
from src.api.dependencies.database_deps import AlchemySessionDeps
from src.domain.dtos.config.config_dtos import (
    LineProcessesOutputsConfigDto,
    LineProcessesOutputsParams,
    OutputConfigDto,
    SummaryYieldTotalDot,
)
from src.domain.dtos.process.process_dtos import ProcessDto
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.enums.endpoint_tag_enum import EApiTag
from src.domain.services.config_service import ConfigService
from src.infrastructure.logging.config import get_logger

logger = get_logger("Config Resource")
router = APIRouter(prefix="/admin/config", tags=[EApiTag.CONFIG])


@router.get("/output", response_model=ApiSingletonResponse[OutputConfigDto], name="Output Config")
async def get_output_related_config(
    async_session: AlchemySessionDeps, redis: RedisClientDeps, cache_manager: CacheManagerDeps
):
    config = ConfigService(async_session=async_session, cache_manager=cache_manager, redis=redis)
    return await config.get_output_configs()


@router.get(
    "/lines-outputs",
    response_model=ApiSingletonResponse[LineProcessesOutputsConfigDto],
    name="lines and outputs Config",
)
async def get_today_lines_outputs(
    params: Annotated[LineProcessesOutputsParams, Query()],
    async_session: AlchemySessionDeps,
    redis: RedisClientDeps,
    cache_manager: CacheManagerDeps,
):
    config = ConfigService(async_session=async_session, cache_manager=cache_manager, redis=redis)
    return await config.get_outputs_by_process(
        process_id=params.process_id, today=params.today, shift=params.shift
    )


@router.get(
    "/processes", response_model=ApiSingletonResponse[list[ProcessDto]], name="All process"
)
async def get_all_processes(
    async_session: AlchemySessionDeps, redis: RedisClientDeps, cache_manager: CacheManagerDeps
):
    config = ConfigService(async_session=async_session, cache_manager=cache_manager, redis=redis)
    return await config.get_all_processes_config()


@router.get(
    "/summary-yields",
    response_model=ApiSingletonResponse[SummaryYieldTotalDot],
    name="Get all area summary yield's outputs",
)
async def get_today_all_area_summary_yields(
    async_session: AlchemySessionDeps, redis: RedisClientDeps, cache_manager: CacheManagerDeps
):
    config = ConfigService(async_session=async_session, cache_manager=cache_manager, redis=redis)
    return await config.get_summary_yield_for_all_area()
