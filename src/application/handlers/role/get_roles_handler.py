from sqlalchemy.ext.asyncio import AsyncSession

from src.application.queries.role.get_roles_query import GetRolesQuery
from src.domain.dtos.permission.permission_dtos import PermissionDto
from src.domain.dtos.response_dtos import ApiCollectionResponse
from src.domain.dtos.role.role_dtos import RoleDto
from src.domain.dtos.view.view_dtos import ViewDto
from src.domain.utils.pagination_helper import calculatePaginationParmas
from src.infrastructure.repositories.role.role_repository import RoleRepository


class GetRolesHandler:
    def __init__(self, async_session: AsyncSession, role_repo: RoleRepository):
        self.async_session = async_session
        self.role_repo = role_repo

    async def handle(self, query: GetRolesQuery):
        async with self.async_session.begin():
            roles_model = await self.role_repo.find_all_roles_contain_permissions()

            role_dtos = [
                RoleDto(
                    id=r.id,
                    role=r.role,
                    remark=r.remark,
                    permissions=[
                        PermissionDto(id=p.id, action=p.action, resource=p.resource)
                        for p in (r.permissions or [])
                    ],
                    views=[
                        ViewDto(id=v.id, menu=v.menu, miscellaneous=v.miscellaneous, note=v.note)
                        for v in (r.views or [])
                    ],
                )
                for r in (roles_model or [])
            ]

        return ApiCollectionResponse(
            status="success",
            message="Retrieved roles successfully.",
            data=role_dtos,
            metadata=calculatePaginationParmas(
                page=query.page, page_size=query.page, total=len(role_dtos)
            ),
            error=None,
        )
