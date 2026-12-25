from redis.asyncio import Redis  # noqa: I001
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.queries.output.get_outputs_query import GetOutputsQuery
from src.domain.dtos.output.output_dtos import OutputDto
from src.domain.dtos.response_dtos import ApiCollectionResponse
from src.domain.entities.user_entity import UserEntity
from src.domain.utils.cache.redis_helper import CacheManager
from src.domain.utils.pagination_helper import calculateOffset, calculatePaginationParmas
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.repositories.output.output_repository import OutputRepository

# dto
from src.domain.dtos.joborder.joborder_dtos import JobOrderDto
from src.domain.dtos.line_process.line_process_dtos import LineProcessFlatDto
from src.domain.dtos.process.process_dtos import ProcessDto
from src.domain.dtos.project.project_dtos import ProjectDto
from src.domain.dtos.workorder.workorder_dtos import WorkOrderDto


class GetOutputsHandler:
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

    async def handle(self, query: GetOutputsQuery):
        async with self.async_session.begin():
            (outputs, total) = await self.output_repo.find_all_with_pagination(
                page_size=query.page_size,
                offset=calculateOffset(
                    page=query.page,
                    page_size=query.page_size,
                ),
                search=query.search,
                process_id=query.process_id,
                project_id=query.project_id,
                line_process_id=query.line_process_id,
                workorder_id=query.workorder_id,
                joborder_id=query.joborder_id,
                shift=query.shift,
                status=query.status,
                publish_date=query.publish_date,
                output_yield=query.output_yield,
            )

        # log
        setActorContext(user_id=self.user.id)

        return ApiCollectionResponse(
            status="success",
            message="Retrieved outputs successfully.",
            data=[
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
                        line_id=o.line_process.line_id,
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
            else [],
            metadata=calculatePaginationParmas(
                page=query.page,
                page_size=query.page_size,
                total=total,
            ),
        )
