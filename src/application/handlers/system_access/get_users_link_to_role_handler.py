from sqlalchemy.ext.asyncio import AsyncSession

from src.application.queries.system_access.get_users_link_to_role_query import (
    GetUsersLinkToRoleQuery,
)
from src.domain.dtos.response_dtos import ApiCollectionResponse
from src.domain.dtos.role.role_dtos import RoleDto
from src.domain.dtos.user.user_dtos import UserDto
from src.domain.entities.user_entity import UserEntity
from src.domain.utils.pagination_helper import calculateOffset
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.repositories.role.role_repository import RoleRepository
from src.infrastructure.repositories.user.user_repository import UserRepositoy


class GetUsersLinkToRoleHandler:
    def __init__(
        self,
        async_session: AsyncSession,
        user: UserEntity,
        user_repo: UserRepositoy,
        role_repo: RoleRepository,
    ):
        self.async_session = async_session
        self.user = user
        self.user_repo = user_repo
        self.role_repo = role_repo

    async def handle(self, query: GetUsersLinkToRoleQuery):

        async with self.async_session.begin():
            users_roles = await self.user_repo.find_any_users_contain_role(
                role_id=query.role_id,
                page_size=query.page_size,
                offset=calculateOffset(page=query.page, page_size=query.page_size),
            )

            user_dto = [
                UserDto(
                    id=user_role.id,
                    email=user_role.email,
                    first_name=user_role.first_name,
                    last_name=user_role.last_name,
                    bio=user_role.bio,
                    asset_identifier=user_role.asset_identifier,
                    role=RoleDto(id=user_role.roles[0].id, role=user_role.roles[0].role)
                    if len(user_role.roles) > 0
                    else None,
                    created_at=user_role.created_at,
                    updated_at=user_role.updated_at,
                )
                for user_role in (users_roles or [])
                if user_role is not None
            ]

        setActorContext(user_id=self.user.id)

        return ApiCollectionResponse(
            status="success", message="Retrieved users' roles successfully.", data=user_dto
        )
