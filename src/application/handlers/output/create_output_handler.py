from datetime import date

from fastapi import HTTPException, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.output.create_output_command import CreateOutputCommand
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.entities.user_entity import UserEntity
from src.domain.enums.api_entities.api_production_status_entity_enum import (
    ELineStatus,
    EProdStatus,
)
from src.domain.enums.authorities_enum import EAction, EResource
from src.domain.services.auditing_service import AudittingService
from src.domain.services.system_cache_service import SystemCacheService
from src.domain.utils.cache.redis_helper import CacheManager
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.models.output.output_model import OutputModel
from src.infrastructure.repositories.line_process.line_process_repository import (
    LineProcessRepository,
)
from src.infrastructure.repositories.output.output_repository import OutputRepository


class CreateOutputHandler:
    def __init__(
        self,
        async_session: AsyncSession,
        cache_manager: CacheManager,
        redis: Redis,
        user: UserEntity,
        auditting_service: AudittingService,
        output_repo: OutputRepository,
        line_process: LineProcessRepository,
        system_cache: SystemCacheService,
    ):
        self.async_session = async_session
        self.user = user
        self.redis = redis
        self.auditting_service = auditting_service
        self.cache_manager = cache_manager
        self.output_repo = output_repo
        self.line_process_repo = line_process
        self.system_cache = system_cache

    async def handle(self, command: CreateOutputCommand):
        async with self.async_session.begin():
            output = await self.output_repo.find_output_by_combination(
                process_id=command.process_id, wo_id=command.wo_id
            )

            # --- if exist check whether the line is being run
            if output is not None:
                if output.status == EProdStatus.RUNNING:
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail="This output is being run, you can not create duplicate output.",
                    )

                elif output.status == EProdStatus.CLOSED:
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail="Sorry you can not run output which is already closed.",
                    )

                elif output.status == EProdStatus.CUT_OFF_MAINTENANCE:
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail="""
                        Sorry,This output is already existed, and it is under maintenance mode.
                        """,
                    )

                elif output.status == EProdStatus.CUT_OFF_DOWNTIME:
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail="""
                        Sorry,This output is already existed, and it is under downtime mode.
                        """,
                    )
                else:
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail="Sorry, System does not allow you to create duplicate output.",
                    )

            # """
            # @Note:
            # - Check whether line is in running mode; otherwise, reject output creation
            # """

            line_process = await self.line_process_repo.find_line_process_by_id(
                line_process_id=command.line_process_id
            )

            if line_process is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Sorry, there is no line exists, please check your line",
                )

            if line_process.status != ELineStatus.UPTIME:
                local_status = (
                    f" Currently,line is not ready to run for {line_process.status} status mode"
                )
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"{local_status}, please check line status.",
                )

            output_model = OutputModel()
            output_model.process_id = command.process_id
            output_model.workorder_id = command.wo_id
            output_model.joborder_id = command.jo_id
            output_model.project_id = command.project_id
            output_model.downtime_info_id = command.downtime_info_id
            output_model.defection_info_id = command.defection_info_id
            output_model.location_id = command.location_id
            output_model.line_process_id = command.line_process_id
            output_model.shift = command.shift
            output_model.cycle_time = command.cycle_time
            output_model.operation_ratio = command.operation_ratio
            output_model.output_yield = command.output_yield
            output_model.output_actual = command.output_actual
            output_model.defect_qty = command.defect_qty
            output_model.status = command.status
            output_model.downtime_minutes = command.downtime_minutes
            output_model.remark = command.remark
            output_model.start_datetime = command.start_datetime
            output_model.end_datetime = command.end_datetime
            output_model.publish_date = command.publish_date
            output_model.creator_id = self.user.id

            await self.output_repo.create_output(model=output_model)

            # Update line process status
            line_process.status = ELineStatus.RUNNING
            await self.async_session.flush()

            await self.auditting_service.snapshot_auditting(
                name=self.user.full_name,
                role=self.user.role,
                resource=EResource.OUTPUT,
                action=EAction.WRITE,
            )

        # System automatically set today !
        await self.system_cache.clear_line_processes_cache(process_id=command.process_id)

        await self.system_cache.clear_outputs_cache(
            process_id=command.process_id, today=date.today()
        )

        await self.system_cache.clear_summary_yields_cache()

        # --- log
        setActorContext(user_id=self.user.id)

        return ApiSingletonResponse(
            status="success",
            message="Create output successfully.",
            data=None,
        )
