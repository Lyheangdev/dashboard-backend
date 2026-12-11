from datetime import date

from fastapi import BackgroundTasks
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.dtos.config.config_dtos import ClientContextDto
from src.domain.dtos.joborder.joborder_dtos import JobOrderDto
from src.domain.dtos.line_process.line_process_dtos import LineProcessFlatDto
from src.domain.dtos.output.output_dtos import OutputDto
from src.domain.dtos.process.process_dtos import ProcessDto
from src.domain.dtos.project.project_dtos import ProjectDto
from src.domain.dtos.pub_sub_dtos import SSEEventBroker
from src.domain.dtos.workorder.workorder_dtos import WorkOrderDto
from src.domain.enums.pub_sub_key_enum import PubSubKey
from src.domain.services.config_service import ConfigService
from src.domain.services.stats_service import StatsService
from src.domain.utils.cache.cache_key import CacheKey
from src.domain.utils.cache.redis_helper import CacheManager
from src.domain.utils.publish_helper import publish_event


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

        summary_yield_result = await output_config_service.query_summary_yields()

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
        # stats_key = CacheKey.get_general_stats_cache_key()
        # await self.cache_manager.wipe_out_cache(key=stats_key)
        # --- revalidate general stats
        config_service = ConfigService(
            async_session=self.async_session, cache_manager=self.cache_manager, redis=self.redis
        )

        line_processes = await config_service.query_line_processes(process_id=process_id)

        # --- Publish to redis and send to frontend through SSE event
        await publish_event(
            channel=PubSubKey.LINE_PROCESSES,
            redis=self.redis,
            schema=SSEEventBroker(
                event=PubSubKey.LINE_PROCESSES,
                message=[
                    LineProcessFlatDto(
                        line_id=lp.id,
                        line_name=lp.line.name if lp.line is not None else None,
                        line_status=lp.status if lp.line is not None else None,
                        process_id=lp.process.id if lp.process is not None else None,
                        process_name=lp.process.process if lp.process is not None else None,
                    )
                    for lp in line_processes
                ]
                if len(line_processes) > 0
                else [],
                optional=ClientContextDto(process_id=process_id),
            ),
        )

    async def run_outputs_processsing(self, process_id: int, today: date):
        # --- clear general stats
        # stats_key = CacheKey.get_general_stats_cache_key()
        # await self.cache_manager.wipe_out_cache(key=stats_key)
        # --- revalidate general stats
        config_service = ConfigService(
            async_session=self.async_session, cache_manager=self.cache_manager, redis=self.redis
        )

        (__, outputs) = await config_service.query_line_processes_and_outputs(
            process_id=process_id, today=today
        )

        # --- Publish to redis and send to frontend through SSE event
        await publish_event(
            channel=PubSubKey.OUTPUTS,
            redis=self.redis,
            schema=SSEEventBroker(
                event=PubSubKey.OUTPUTS,
                message=[
                    OutputDto(
                        id=o.id,
                        process=ProcessDto(
                            id=o.process.id,
                            process=o.process.process,
                            note=o.process.note,
                        )
                        if o.process is not None
                        else None,
                        workorder=WorkOrderDto(
                            id=o.workorder.id,
                            project_id=o.project_id,
                            code=o.workorder.code,
                            status=o.workorder.status,
                            note=o.workorder.note,
                        )
                        if o.workorder is not None
                        else None,
                        joborder=JobOrderDto(
                            id=o.joborder.id,
                            workorder_id=o.workorder_id,
                            code=o.joborder.code,
                            qty=o.joborder.qty,
                            note=o.joborder.note,
                        )
                        if o.joborder is not None
                        else None,
                        project=ProjectDto(
                            id=o.project.id,
                            name=o.project.name,
                            customer_id=None,
                            note=o.project.note,
                            unit_per_hour=o.project.unit_per_hour or 0,
                        )
                        if o.project is not None
                        else None,
                        downtime_info_id=o.downtime_info_id,
                        defection_info_id=o.defection_info_id,
                        location_id=o.location_id,
                        line_process=LineProcessFlatDto(
                            line_id=o.line_process.id,
                            process_id=o.line_process.process_id
                            if o.line_process is not None
                            else None,
                            line_name=o.line_process.line.name
                            if o.line_process.line is not None
                            else None,
                            line_status=o.line_process.status,
                            process_name=o.line_process.process.process
                            if o.line_process.process
                            else None,
                        )
                        if o.line_process is not None
                        else None,
                        shift=o.shift,
                        cycle_time=o.cycle_time,
                        operation_ratio=o.operation_ratio,
                        output_actual=o.output_actual,
                        output_yield=o.output_yield,
                        downtime_minutes=o.downtime_minutes,
                        defect_qty=o.defect_qty,
                        publish_date=o.publish_date,
                        remark=o.remark,
                        status=o.status,
                        start_datetime=o.start_datetime,
                        end_datetime=o.end_datetime,
                        created_at=o.created_at,
                    )
                    for o in (outputs or [])
                ]
                if len(outputs) > 0
                else [],
                optional=ClientContextDto(process_id=process_id),
            ),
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

    async def clear_outputs_cache(self, *, process_id: int, today: date):
        # --- run configs processing in background
        self.backgroundTask.add_task(
            self.run_outputs_processsing, process_id=process_id, today=today
        )

    async def clear_common_caches(self):
        # --- run stats processing in background
        self.backgroundTask.add_task(self.run_general_stats_cache_processing)

        # --- run configs processing in background
        self.backgroundTask.add_task(self.run_general_output_config_processing)
