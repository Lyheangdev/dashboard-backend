from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.queries.user.get_user_query import GetUserQuery
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.dtos.user.user_dtos import UserDto
from src.domain.entities.user_entity import UserEntity
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.repositories.user.user_repository import UserRepositoy


class GetUserHandler:
    def __init__(self, async_session: AsyncSession, user: UserEntity, user_repo: UserRepositoy):
        self.async_session = async_session
        self.user_repo = user_repo
        self.user = user

    async def handle(self, query: GetUserQuery):
        async with self.async_session.begin():
            user = await self.user_repo.find_user_by_id(id=query.user_id)

            if user is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="User not found!"
                )

            user_dto = UserDto(
                id=user.id,
                email=user.email,
                first_name=user.first_name,
                last_name=user.last_name,
                bio=user.bio,
                code=user.code,
                status=user.status,
                isBanned=user.isBanned,
                asset_identifier=user.asset.file_path if user.asset is not None else None,
                created_at=user.created_at,
                updated_at=user.updated_at,
            )

        setActorContext(user_id=self.user.id)

        return ApiSingletonResponse(
            status="success",
            message="Retrieved user successfully.",
            data=user_dto,
        )
