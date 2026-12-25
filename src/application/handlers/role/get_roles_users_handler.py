from sqlalchemy.ext.asyncio import AsyncSession

from src.application.queries.role.get_roles_users_query import GetRolesUsersQuery
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.dtos.role.role_dtos import ConfigUsersRolesDto, RoleDto, RoleUserDto
from src.infrastructure.repositories.role.role_repository import RoleRepository
from src.infrastructure.repositories.user.user_repository import UserRepositoy


class GetRolesUsersHandler:
    def __init__(
        self, async_session: AsyncSession, role_model: RoleRepository, user_repo: UserRepositoy
    ):
        self.async_session = async_session
        self.role_model = role_model
        self.user_repo = user_repo

    async def handle(self, query: GetRolesUsersQuery):
        async with self.async_session.begin():
            users_model = await self.user_repo.find_all_without_pagination()
            roles_model = await self.role_model.find_all_pure_roles()

            users_dto = [
                RoleUserDto(
                    id=u.id,
                    code=u.code,
                    email=u.email,
                    first_name=u.first_name,
                    last_name=u.last_name,
                )
                for u in (users_model or [])
            ]

            roles_dto = [
                RoleDto(
                    id=r.id,
                    role=r.role,
                    remark=r.remark,
                )
                for r in (roles_model or [])
            ]

        return ApiSingletonResponse(
            status="success",
            message="Retrived config users & roles successfully.",
            data=ConfigUsersRolesDto(users=users_dto, roles=roles_dto),
        )
