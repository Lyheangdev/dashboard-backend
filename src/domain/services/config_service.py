from collections import defaultdict
from datetime import date

from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.dtos.config.config_dtos import (
    LineProcessesOutputsConfigDto,
    OutputConfigDto,
    SummaryYieldsDto,
    SummaryYieldTotalDot,
)
from src.domain.dtos.defection_info.defection_info_dtos import DefectionInfoDto
from src.domain.dtos.downtime_info.downtime_info_dtos import DowntimeInfoDto
from src.domain.dtos.joborder.joborder_dtos import JobOrderDto
from src.domain.dtos.line_process.line_process_dtos import LineProcessFlatDto
from src.domain.dtos.location.location_dtos import LocationDto
from src.domain.dtos.output.output_dtos import OutputDto
from src.domain.dtos.process.process_dtos import ProcessDto
from src.domain.dtos.project.project_dtos import ProjectDto
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.dtos.workorder.workorder_dtos import WorkOrderDto
from src.domain.enums.api_entities.api_shift_entiry_enum import EShift
from src.domain.utils.cache.cache_key import CacheKey
from src.domain.utils.cache.redis_helper import CacheManager
from src.domain.utils.time_helper import get_system_determine_today
from src.infrastructure.repositories.defection_info.defection_info_repository import (
    DefectionInfoRepositoy,
)
from src.infrastructure.repositories.downtime_info.donwtime_repository import (
    DowntimeInfoRepositoy,
)
from src.infrastructure.repositories.joborder.joborder_repository import JobOrderRepository
from src.infrastructure.repositories.line_process.line_process_repository import (
    LineProcessRepository,
)
from src.infrastructure.repositories.location.location_repository import LocationRepositoy
from src.infrastructure.repositories.output.output_repository import OutputRepository
from src.infrastructure.repositories.process.process_repository import ProcessRepositoy
from src.infrastructure.repositories.project.project_repository import ProjectRepository
from src.infrastructure.repositories.workorder.workorder_repository import WorkOrderRepository


class ConfigService:
    def __init__(self, async_session: AsyncSession, cache_manager: CacheManager, redis: Redis):
        self.async_session = async_session
        self.cache_manager = cache_manager
        self.redis = redis

    async def query_all_area_summary_yields(self):
        """
        @Description: This query day & night shift summary yield for today
        """
        summary_yield_key = CacheKey.get_config_summary_yields_key()
        cache_data = await self.cache_manager.obtain_cache(
            key=summary_yield_key, parse_schema=SummaryYieldTotalDot
        )

        today = get_system_determine_today()

        if cache_data is None:
            async with self.async_session.begin():
                output_repo = OutputRepository(async_session=self.async_session)
                result = await output_repo.analyse_summary_all_area_yields(today=today)
                grouped_result = defaultdict(list)

                for row in result:
                    grouped_result[row.shift].append(
                        SummaryYieldsDto(
                            process_id=row.process_id,
                            process_name=row.process_name,
                            shift=row.shift,
                            overall_yield=row.overall_yield,
                        )
                    )

                cache_data = SummaryYieldTotalDot(
                    day=sorted(
                        grouped_result.get(EShift.DAY_SHIFT, []), key=lambda x: x.process_name
                    ),
                    night=sorted(
                        grouped_result.get(EShift.NIGHT_SHIFT, []), key=lambda x: x.process_name
                    ),
                )

                # --- Save freshed data into cached
                await self.cache_manager.save_into_cache(
                    key=summary_yield_key, payload=cache_data
                )

        return cache_data

    async def get_summary_yield_for_all_area(self):
        all_area_yields_summary = await self.query_all_area_summary_yields()
        return ApiSingletonResponse(
            status="success",
            message="Retrieved summary yield success.",
            data=all_area_yields_summary,
        )

    async def query_all_processes_config(self):
        """
        @Description: This query all available process
        """
        cache_key = CacheKey.get_all_processes_key()
        cached_data = await self.cache_manager.obtain_cache(
            key=cache_key, parse_schema=list[ProcessDto]
        )
        if cached_data is None:
            async with self.async_session.begin():
                processes = await ProcessRepositoy(
                    async_session=self.async_session
                ).find_all_without_pagination()
                cached_data = (
                    [ProcessDto(id=p.id, process=p.process, note=p.note) for p in processes]
                    if len(processes) > 0
                    else []
                )

                # --- Save into cache
                await self.cache_manager.save_into_cache(key=cache_key, payload=cached_data)
        return cached_data

    async def get_all_processes_config(self):
        all_processes = await self.query_all_processes_config()
        return ApiSingletonResponse(
            status="success",
            message="get processes config success.",
            data=all_processes if all_processes is not None else [],
        )

    async def query_output_configs(self):
        """
        @Description: This query all configure for select option in Ouput form
        """
        # cache_key = CacheKey.get_config_output_key()
        # cache_data = await self.cache_manager.obtain_cache(
        #     key=cache_key, parse_schema=OutputConfigDto
        # )
        # if cache_data is None:
        async with self.async_session.begin():
            processes = await ProcessRepositoy(
                async_session=self.async_session
            ).find_all_without_pagination()
            line_processes = await LineProcessRepository(
                async_session=self.async_session
            ).find_all_without_pagination()
            workorders = await WorkOrderRepository(
                async_session=self.async_session
            ).find_all_without_pagination()
            projects = await ProjectRepository(
                async_session=self.async_session
            ).find_all_without_pagination()
            locations = await LocationRepositoy(
                asyn_session=self.async_session
            ).find_all_without_pagination()
            joborders = await JobOrderRepository(
                async_session=self.async_session
            ).find_all_without_pagination()

            downtime_infos = await DowntimeInfoRepositoy(
                asyn_session=self.async_session
            ).find_all_without_pagination()

            defection_infos = await DefectionInfoRepositoy(
                asyn_session=self.async_session
            ).find_all_without_pagination()

            cache_data = OutputConfigDto(
                processes=[ProcessDto(id=p.id, process=p.process, note=p.note) for p in processes]
                if len(processes) > 0
                else [],
                line_processes=[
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
                projects=[
                    ProjectDto(
                        id=p.id,
                        name=p.name,
                        note=p.note,
                        unit_per_hour=p.unit_per_hour or 0,
                    )
                    for p in projects
                ]
                if len(projects) > 0
                else None,
                workorders=[
                    WorkOrderDto(
                        id=w.id,
                        project_id=w.project_id,
                        code=w.code,
                        status=w.status,
                        note=w.note,
                    )
                    for w in workorders
                ]
                if len(workorders) > 0
                else [],
                joborders=[
                    JobOrderDto(
                        id=j.id,
                        code=j.code,
                        qty=j.qty,
                        note=j.note,
                        workorder_id=j.workorder_id,
                    )
                    for j in joborders
                ]
                if len(joborders) > 0
                else None,
                locations=[
                    LocationDto(id=loc.id, location=loc.location, remark=loc.remark)
                    for loc in locations
                ]
                if len(locations) > 0
                else [],
                downtime_infos=[
                    DowntimeInfoDto(id=di.id, code=di.code, symptom=di.symptom, remark=di.remark)
                    for di in downtime_infos
                ]
                if len(downtime_infos) > 0
                else [],
                defection_infos=[
                    DefectionInfoDto(id=dfi.id, mode=dfi.mode, note=dfi.note)
                    for dfi in defection_infos
                ]
                if len(defection_infos) > 0
                else [],
            )
            # --- Save general output select options config into cache
            # await self.cache_manager.save_into_cache(key=cache_key, payload=cache_data)
        return cache_data

    async def get_output_configs(self):
        response = await self.query_output_configs()
        return ApiSingletonResponse(
            status="success",
            message="Retrieved output configs successfully.",
            data=response,
        )

    async def query_current_process_lines(self, process_id: int):
        """
        @Description: Query line process by process id
        """
        cache_key = CacheKey.get_all_lines_process_by_process(process_id=process_id)
        cached_data = await self.cache_manager.obtain_cache(
            key=cache_key, parse_schema=list[LineProcessFlatDto]
        )
        if cached_data is None:
            async with self.async_session.begin():
                line_process_repo = LineProcessRepository(async_session=self.async_session)
                process_lines = await line_process_repo.find_some_by_process_id(
                    process_id=process_id
                )
                cached_data = (
                    [
                        LineProcessFlatDto(
                            line_id=lp.id,
                            line_name=lp.line.name if lp.line is not None else None,
                            line_status=lp.status if lp.line is not None else None,
                            process_id=lp.process.id if lp.process is not None else None,
                            process_name=lp.process.process if lp.process is not None else None,
                        )
                        for lp in process_lines
                    ]
                    if len(process_lines) > 0
                    else []
                )

                # --- Save freshed data based on process into cache
                await self.cache_manager.save_into_cache(key=cache_key, payload=cached_data)
        return cached_data

    async def query_process_outputs(self, process_line_ids: list[int], today: date, shift: int):
        """
        @Description: Query outputs by current process
        """
        async with self.async_session.begin():
            output_repo = OutputRepository(async_session=self.async_session)
            outputs = await output_repo.find_some_by_params(
                line_process_ids=process_line_ids, today=today, shift=shift
            )
        return outputs

    async def query_line_processes_and_outputs(self, process_id: int, today: date, shift: int):
        process_lines_dto = await self.query_current_process_lines(process_id=process_id)
        process_line_ids = [line_process.line_id for line_process in (process_lines_dto or [])]
        outputs = await self.query_process_outputs(
            process_line_ids=process_line_ids, today=today, shift=shift
        )
        outputs_dto = (
            [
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
                        process_id=o.line_process.process_id,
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
            else []
        )
        return (process_lines_dto, outputs_dto)

    async def get_outputs_by_process(self, process_id: int, today: date, shift: int):
        (process_lines, outputs) = await self.query_line_processes_and_outputs(
            process_id=process_id, today=today, shift=shift
        )
        return ApiSingletonResponse(
            status="success",
            message="Retrieved line process outputs successfully.",
            data=LineProcessesOutputsConfigDto(
                line_processes=process_lines,
                outputs=outputs,
            ),
        )
