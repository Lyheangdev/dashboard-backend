from sqlalchemy.ext.asyncio import AsyncSession

from src.application.queries.view.get_views_roles_query import GetViewsRolesQuery
from src.domain.dtos.response_dtos import ApiCollectionResponse
from src.domain.dtos.view.view_dtos import RoleViewDto, ViewDto
from src.domain.utils.pagination_helper import calculatePaginationParmas
from src.infrastructure.repositories.role.role_repository import RoleRepository
from src.infrastructure.repositories.view.view_repository import ViewRepositoy


class GetViewsRolesHandler:
    def __init__(
        self, async_session: AsyncSession, role_repo: RoleRepository, view_repo: ViewRepositoy
    ):
        self.async_session = async_session
        self.view_repo = view_repo
        self.role_repo = role_repo

    async def handle(self, query: GetViewsRolesQuery):
        async with self.async_session.begin():
            roles_model = await self.role_repo.find_any_roles_contain_views()

            roles_menus_dtos = [
                RoleViewDto(
                    role_id=rv.id,
                    role=rv.role,
                    views=[
                        ViewDto(id=v.id, menu=v.menu, note=v.note, miscellaneous=v.miscellaneous)
                        for v in (rv.views or [])
                    ],
                )
                for rv in (roles_model or [])
            ]

        return ApiCollectionResponse(
            status="success",
            message="Retrieved roles successfully.",
            data=roles_menus_dtos,
            metadata=calculatePaginationParmas(
                page=query.page, page_size=query.page_size, total=len(roles_menus_dtos)
            ),
        )
