from datetime import date

from fastapi import HTTPException, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.output.update_output_command import UpdateOutputCommand
from src.domain.dtos.output.output_dtos import UpdateOutputDto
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
from src.infrastructure.repositories.line_process.line_process_repository import (
    LineProcessRepository,
)
from src.infrastructure.repositories.output.output_repository import OutputRepository


class UpdateOutputHandler:
    def __init__(
        self,
        async_session: AsyncSession,
        cache_manager: CacheManager,
        redis: Redis,
        auditting_service: AudittingService,
        user: UserEntity,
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

    async def handle(self, command: UpdateOutputCommand):
        async with self.async_session.begin():
            output_model = await self.output_repo.find_output_by_id(output_id=command.output_id)

            if output_model is None:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Output does not exist.",
                )

            # --- Ownership check
            if not self.user.checkAuthorizedOwnership(user_id=output_model.creator_id):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Only the record owner can perform this action.",
                )

            # """
            # @Description:
            # - If current line is close, system should be rejected.
            # """
            if output_model.status == EProdStatus.CLOSED:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Sorry, this output is already closed.",
                )

            line_process = await self.line_process_repo.find_line_process_by_id(
                line_process_id=output_model.line_process_id
            )

            if line_process is None:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Sorry, line process is not found.",
                )

            model_from_dto = UpdateOutputDto.model_validate(command)

            filter_keys = {
                field: value
                for field, value in model_from_dto.model_dump(
                    exclude_unset=True,
                    exclude_none=True,
                ).items()
                if bool(value)
            }

            if not filter_keys:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="There is no field to update!",
                )

            if len(filter_keys.keys()) == 0:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="There is no field to update!",
                )

            for field, value in filter_keys.items():
                # --- Update line process status
                if field == "status":
                    if value == EProdStatus.RUNNING:
                        line_process.status = ELineStatus.RUNNING
                        await self.async_session.flush()
                        await self.system_cache.clear_line_processes_cache(
                            process_id=output_model.process_id
                        )
                    elif value == EProdStatus.CUT_OFF_MAINTENANCE:
                        line_process.status = ELineStatus.MAINTENANCE
                        await self.async_session.flush()
                        await self.system_cache.clear_line_processes_cache(
                            process_id=output_model.process_id
                        )
                    elif value == EProdStatus.CUT_OFF_DOWNTIME:
                        line_process.status = ELineStatus.DOWNTIME
                        await self.async_session.flush()
                        await self.system_cache.clear_line_processes_cache(
                            process_id=output_model.process_id
                        )

                setattr(output_model, field, value)

            await self.async_session.flush()

            await self.auditting_service.snapshot_auditting(
                name=self.user.full_name,
                role=self.user.role,
                resource=EResource.OUTPUT,
                action=EAction.UPDATE,
            )

        # System automatically set today !
        await self.system_cache.clear_outputs_cache(
            process_id=output_model.process_id, today=date.today()
        )

        await self.system_cache.clear_summary_yields_cache()

        # --- log
        setActorContext(user_id=self.user.id)

        return ApiSingletonResponse(
            status="success",
            message="Update output successfully.",
            data=None,
        )
