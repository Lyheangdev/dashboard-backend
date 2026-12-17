from datetime import date

from fastapi import BackgroundTasks
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.dtos.config.config_dtos import ClientContextDto
from src.domain.dtos.pub_sub_dtos import SSEEventBroker
from src.domain.enums.pub_sub_key_enum import PubSubKey
from src.domain.services.config_service import ConfigService
from src.domain.services.stats_service import StatsService
from src.domain.utils.cache.cache_key import CacheKey
from src.domain.utils.cache.redis_helper import CacheManager
from src.domain.utils.publish_helper import publish_event
from src.domain.utils.time_helper import get_system_determine_shift, get_system_determine_today


class SystemCacheService:
    def __init__(
        self,
        async_session: AsyncSession,
        redis: Redis,
        cache_manager: CacheManager,
        backgroundTask: BackgroundTasks,
    ):
        self.async_session = async_session
        self.redis = redis
        self.cache_manager = cache_manager
        self.backgroundTask = backgroundTask

    async def run_summary_yield_cache_processing(self):
        summary_yield_key = CacheKey.get_config_summary_yields_key()
        await self.cache_manager.wipe_out_cache(key=summary_yield_key)

        # --- Revalidate summary yield
        output_config_service = ConfigService(
            async_session=self.async_session, cache_manager=self.cache_manager, redis=self.redis
        )

        summary_yield_result = await output_config_service.query_all_area_summary_yields()

        # --- Publish to redis and send to frontend through SSE event
        await publish_event(
            channel=PubSubKey.SUMMARY_YEILD,
            redis=self.redis,
            schema=SSEEventBroker(event=PubSubKey.SUMMARY_YEILD, message=summary_yield_result),
        )

    async def run_general_stats_cache_processing(self):
        # --- clear general stats
        stats_key = CacheKey.get_general_stats_cache_key()
        await self.cache_manager.wipe_out_cache(key=stats_key)

        # --- revalidate general stats
        stats_service = StatsService(
            async_session=self.async_session, cache_manager=self.cache_manager, redis=self.redis
        )

        stats_result = await stats_service.query_general_stats()

        # --- Publish to redis and send to frontend through SSE event
        await publish_event(
            channel=PubSubKey.GENERAL_STATS,
            redis=self.redis,
            schema=SSEEventBroker(event=PubSubKey.GENERAL_STATS, message=stats_result),
        )

    async def run_general_output_config_processing(self):
        # --- clear global output config
        output_config_key = CacheKey.get_config_output_key()
        await self.cache_manager.wipe_out_cache(key=output_config_key)

        # --- revalidate general output config
        output_config_service = ConfigService(
            async_session=self.async_session, cache_manager=self.cache_manager, redis=self.redis
        )
        output_config = await output_config_service.query_output_configs()

        # --- Publish to redis and send to frontend through SSE event
        await publish_event(
            channel=PubSubKey.GENERAL_OUTPUT_CONFIG,
            redis=self.redis,
            schema=SSEEventBroker(event=PubSubKey.GENERAL_OUTPUT_CONFIG, message=output_config),
        )

    async def run_line_processes_processsing(self, process_id: int):
        # --- clear general stats
        cache_key = CacheKey.get_all_lines_process_by_process(process_id=process_id)
        await self.cache_manager.wipe_out_cache(key=cache_key)

        config_service = ConfigService(
            async_session=self.async_session,
            cache_manager=self.cache_manager,
            redis=self.redis,
        )

        line_processes = await config_service.query_current_process_lines(process_id=process_id)

        # --- Publish to redis and send to frontend through SSE event
        await publish_event(
            channel=PubSubKey.LINE_PROCESSES,
            redis=self.redis,
            schema=SSEEventBroker(
                event=PubSubKey.LINE_PROCESSES,
                message=line_processes,
                optional=ClientContextDto(process_id=process_id),
            ),
        )

    async def run_outputs_processsing(self, process_id: int, today: date, shift: int):
        # --- revalidate general stats
        config_service = ConfigService(
            async_session=self.async_session, cache_manager=self.cache_manager, redis=self.redis
        )

        print("------------ xxxx ---------")
        print(f"today: {today} -- shift: {shift}")

        (__, outputs) = await config_service.query_line_processes_and_outputs(
            process_id=process_id, today=today, shift=shift
        )

        # --- Publish to redis and send to frontend through SSE event
        await publish_event(
            channel=PubSubKey.OUTPUTS_LINE_PROCESS,
            redis=self.redis,
            schema=SSEEventBroker(
                event=PubSubKey.OUTPUTS_LINE_PROCESS,
                message=outputs,
                optional=ClientContextDto(process_id=process_id),
            ),
        )

    async def run_processes_processing(self):
        # --- revalidate general stats
        cache_key = CacheKey.get_all_processes_key()
        await self.cache_manager.wipe_out_cache(key=cache_key)

        config_service = ConfigService(
            async_session=self.async_session, cache_manager=self.cache_manager, redis=self.redis
        )

        all_processes = await config_service.query_all_processes_config()

        # --- Publish to redis and send to frontend through SSE event
        await publish_event(
            channel=PubSubKey.CONFIG_PROCESSES,
            redis=self.redis,
            schema=SSEEventBroker(event=PubSubKey.CONFIG_PROCESSES, message=all_processes),
        )

    # --- run stats processing in background
    async def clear_summary_yields_cache(self):
        self.backgroundTask.add_task(self.run_summary_yield_cache_processing)

    async def clear_stats_cache(self):
        # --- run stats processing in background
        self.backgroundTask.add_task(self.run_general_stats_cache_processing)

    async def clear_output_config_cache(self):
        # --- run configs processing in background
        self.backgroundTask.add_task(self.run_general_output_config_processing)

    async def clear_line_processes_cache(self, *, process_id: int):
        # --- run configs processing in background
        self.backgroundTask.add_task(self.run_line_processes_processsing, process_id=process_id)

    async def clear_outputs_cache(self, *, process_id: int):
        # Noted important for today and shift, system is automatically determined based on
        # Time defined, please check it in time_helper.py file for more detail
        today = get_system_determine_today()
        shift = get_system_determine_shift()

        # --- run configs processing in background
        self.backgroundTask.add_task(
            self.run_outputs_processsing, process_id=process_id, today=today, shift=shift
        )

    async def clear_processes_cache(self):
        self.backgroundTask.add_task(self.run_processes_processing)

    async def clear_common_caches(self):
        # --- run stats processing in background
        self.backgroundTask.add_task(self.run_general_stats_cache_processing)
        # --- run configs processing in background
        self.backgroundTask.add_task(self.run_general_output_config_processing)
