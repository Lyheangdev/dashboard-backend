from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.user.delete_any_users_command import DeleteAnyUsersCommand
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.entities.user_entity import UserEntity
from src.domain.enums.api_entities.api_auditing_status_entity_enum import EAuditingStatus
from src.domain.enums.authorities_enum import EAction, EResource
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.models.auditing.auditing_model import AuditingModel
from src.infrastructure.repositories.auditting.auditting_repository import AudittingRepositoy
from src.infrastructure.repositories.user.user_repository import UserRepositoy


class DeleteAnyUsersHandler:
    def __init__(
        self,
        async_session: AsyncSession,
        user: UserEntity,
        user_repo: UserRepositoy,
        auditting_rep: AudittingRepositoy,
    ):
        self.async_session = async_session
        self.user_repo = user_repo
        self.user = user
        self.auditting_rep = auditting_rep

    async def handle(self, command: DeleteAnyUsersCommand):
        if len(command.user_ids) == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Please provide user ids to delete!",
            )

        async with self.async_session.begin():
            await self.user_repo.delete_any_users_by_ids(user_ids=command.user_ids)
            
            # Write audit log
            auditting_model = AuditingModel()
            auditting_model.user = f"{self.user.first_name} {self.user.last_name}"
            auditting_model.role = self.user.role
            auditting_model.resource = EResource.USER.value
            auditting_model.action = EAction.DELETE_ALL.value
            auditting_model.status = EAuditingStatus.SUCCESS.value
            await self.auditting_rep.create_auditing(auditting_model)

        setActorContext(user_id=self.user.id)
        return ApiSingletonResponse(status="success", message="Delete users successfully.")
