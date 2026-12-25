from sqlalchemy.ext.asyncio import AsyncSession

from src.application.queries.permission.get_permissions_query import GetPermissionsQuery
from src.domain.dtos.permission.permission_dtos import PermissionDto
from src.domain.dtos.response_dtos import ApiCollectionResponse
from src.domain.utils.pagination_helper import calculatePaginationParmas
from src.infrastructure.repositories.permission.permission_repository import PermissionRepositoy


class GetPermissionsHandler:
    def __init__(self, async_session: AsyncSession, repository: PermissionRepositoy):
        self.async_session = async_session
        self.repository = repository

    async def handle(self, query: GetPermissionsQuery):
        async with self.async_session.begin():
            permissions = await self.repository.find_all_without_pagination()

        permissions = [
            PermissionDto(id=p.id, resource=p.resource, action=p.action) for p in permissions
        ]

        return ApiCollectionResponse(
            status="success",
            message="Retrieved permissions successfully.",
            data=permissions,
            metadata=calculatePaginationParmas(
                page=query.page, page_size=query.page_size, total=len(permissions)
            ),
            error=None,
        )
