from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.user.create_user_command import CreateUserCommmand
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.dtos.user.user_dtos import UserDto
from src.domain.entities.user_entity import UserEntity
from src.domain.enums.api_entities.api_auditing_status_entity_enum import EAuditingStatus
from src.domain.enums.authorities_enum import EAction, EResource
from src.domain.utils.security.password_security_helper import hashMyPassword
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.models.auditing.auditing_model import AuditingModel
from src.infrastructure.models.user.user_model import UserModel
from src.infrastructure.repositories.auditting.auditting_repository import AudittingRepositoy
from src.infrastructure.repositories.user.user_repository import UserRepositoy


class CreateUserHandler:
    def __init__(
        self,
        async_session: AsyncSession,
        user: UserEntity,
        user_repo: UserRepositoy,
        auditting_repo: AudittingRepositoy,
    ):
        self.async_session = async_session
        self.user_repo = user_repo
        self.auditting_repo = auditting_repo
        self.user = user

    async def handle(self, command: CreateUserCommmand):
        async with self.async_session.begin():
            user = await self.user_repo.find_user_by_email(email=command.email)

            if user is not None:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Cannot create duplicate user!",
                )

            if self.user.id is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Sorry, creator user not found!",
                )

            # Create the user
            user_model = UserModel()
            user_model.first_name = command.first_name
            user_model.last_name = command.last_name
            user_model.email = command.email
            user_model.password = hashMyPassword(plain_password=command.password)
            user_model.bio = command.bio
            user_model.code = command.code
            user_model.created_by_id = self.user.id
            user_model.created_by = f"{self.user.first_name} {self.user.last_name}"
            await self.user_repo.create_user(user_model)

            # Write audit log
            auditting_model = AuditingModel()
            auditting_model.user = f"{self.user.first_name} {self.user.last_name}"
            auditting_model.role = self.user.role
            auditting_model.resource = EResource.USER.value
            auditting_model.action = EAction.WRITE.value
            auditting_model.status = EAuditingStatus.SUCCESS.value
            await self.auditting_repo.create_auditing(auditting_model)

        # print log
        setActorContext(user_id=self.user.id)

        return ApiSingletonResponse(
            status="success",
            message="User created successfully.",
            data=UserDto(
                id=user_model.id,
                first_name=user_model.first_name,
                last_name=user_model.last_name,
                email=user_model.email,
                bio=user_model.bio,
                code=user_model.code,
                status=user_model.status,
                isBanned=user_model.isBanned,
                asset_identifier=user_model.asset_identifier,
                created_at=user_model.created_at,
                updated_at=user_model.updated_at,
            ),
        )
