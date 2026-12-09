from redis.asyncio import Redis  # noqa: I001
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.queries.output.get_output_query import GetOutputQuery
from src.domain.dtos.output.output_dtos import OutputDto
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.entities.user_entity import UserEntity
from src.domain.utils.cache.redis_helper import CacheManager
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.repositories.output.output_repository import OutputRepository

# dto
from src.domain.dtos.joborder.joborder_dtos import JobOrderDto
from src.domain.dtos.line_process.line_process_dtos import LineProcessFlatDto
from src.domain.dtos.process.process_dtos import ProcessDto
from src.domain.dtos.project.project_dtos import ProjectDto
from src.domain.dtos.workorder.workorder_dtos import WorkOrderDto


# Todoƒ
class GetOutputHandler:
    def __init__(
        self,
        async_session: AsyncSession,
        cache_manager: CacheManager,
        redis: Redis,
        user: UserEntity,
        output_repo: OutputRepository,
    ):
        self.async_session = async_session
        self.user = user
        self.redis = redis
        self.cache_manager = cache_manager
        self.output_repo = output_repo

    async def handle(self, query: GetOutputQuery):
        async with self.async_session.begin():
            output = await self.output_repo.find_output_by_id(output_id=query.output_id)

        # log
        setActorContext(user_id=self.user.id)

        return ApiSingletonResponse(
            status="success",
            message="Retrieved output successfully.",
            data=OutputDto(
                id=output.id,
                process=ProcessDto(
                    id=output.process.id, process=output.process.process, note=output.process.note
                )
                if output.process is not None
                else None,
                workorder=WorkOrderDto(
                    id=output.workorder.id,
                    project_id=output.project_id,
                    code=output.workorder.code,
                    status=output.workorder.status,
                    note=output.workorder.note,
                )
                if output.workorder is not None
                else None,
                joborder=JobOrderDto(
                    id=output.joborder.id,
                    workorder_id=output.joborder_id,
                    code=output.joborder.code,
                    qty=output.joborder.qty,
                    note=output.joborder.note,
                )
                if output.joborder is not None
                else None,
                project=ProjectDto(
                    id=output.project.id,
                    name=output.project.name,
                    customer_id=None,
                    note=output.project.note,
                    unit_per_hour=output.project.unit_per_hour or 0,
                )
                if output.project is not None
                else None,
                downtime_info_id=output.downtime_info_id,
                defection_info_id=output.defection_info_id,
                location_id=output.location_id,
                line_process=LineProcessFlatDto(
                    line_id=output.line_process.id,
                    process_id=output.line_process.process_id,
                    line_name=output.line_process.line.name
                    if output.line_process.line is not None
                    else None,
                    line_status=output.line_process.status,
                    process_name=output.line_process.process.process
                    if output.line_process.process
                    else None,
                )
                if output.line_process is not None
                else None,
                shift=output.shift,
                cycle_time=output.cycle_time,
                operation_ratio=output.operation_ratio,
                output_yield=output.output_yield,
                output_actual=output.output_actual,
                downtime_minutes=output.downtime_minutes,
                defect_qty=output.defect_qty,
                publish_date=output.publish_date,
                remark=output.remark,
                status=output.status,
                start_datetime=output.start_datetime,
                end_datetime=output.end_datetime,
                created_at=output.created_at,
            )
            if output is not None
            else None,
        )
