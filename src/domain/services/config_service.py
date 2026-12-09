from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.dtos.config.config_dtos import OutputConfigDto
from src.domain.dtos.defection_info.defection_info_dtos import DefectionInfoDto
from src.domain.dtos.downtime_info.downtime_info_dtos import DowntimeInfoDto
from src.domain.dtos.joborder.joborder_dtos import JobOrderDto
from src.domain.dtos.line_process.line_process_dtos import LineProcessFlatDto
from src.domain.dtos.location.location_dtos import LocationDto
from src.domain.dtos.process.process_dtos import ProcessDto
from src.domain.dtos.project.project_dtos import ProjectDto
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.dtos.workorder.workorder_dtos import WorkOrderDto
from src.domain.utils.cache.redis_helper import CacheManager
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
from src.infrastructure.repositories.process.process_repository import ProcessRepositoy
from src.infrastructure.repositories.project.project_repository import ProjectRepository
from src.infrastructure.repositories.workorder.workorder_repository import WorkOrderRepository


class ConfigService:
    def __init__(self, async_session: AsyncSession, cache_manager: CacheManager, redis: Redis):
        self.async_session = async_session
        self.cache_manager = cache_manager
        self.redis = redis

    async def getOutputConfigs(self):
        async with self.async_session.begin():
            processes = await ProcessRepositoy(async_session=self.async_session).find_all()
            line_processes = await LineProcessRepository(
                async_session=self.async_session
            ).find_all()

            workorders = await WorkOrderRepository(async_session=self.async_session).find_all()

            projects = await ProjectRepository(async_session=self.async_session).find_all()

            locations = await LocationRepositoy(asyn_session=self.async_session).find_all()

            joborders = await JobOrderRepository(async_session=self.async_session).find_all()

            downtime_infos = await DowntimeInfoRepositoy(
                asyn_session=self.async_session
            ).find_all()

            defection_infos = await DefectionInfoRepositoy(
                asyn_session=self.async_session
            ).find_all()

        return ApiSingletonResponse(
            status="success",
            message="Retrieved output configs successfully.",
            data=OutputConfigDto(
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
            ),
        )
