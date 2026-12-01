from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.queries.role.get_role_query import GetRoleQuery
from src.domain.dtos.permission.permission_dtos import PermissionDto
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.dtos.role.role_dtos import RoleDto
from src.domain.dtos.view.view_dtos import ViewDto
from src.infrastructure.repositories.role.role_repository import RoleRepository


class GetRoleHandler:
    def __init__(self, async_session: AsyncSession, role_repo: RoleRepository):
        self.async_session = async_session
        self.role_repo = role_repo

    async def handle(self, query: GetRoleQuery):
        async with self.async_session.begin():
            role_model = await self.role_repo.find_role_by_id(role_id=query.role_id)

            if role_model is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="Not found role!"
                )

            roleDto = RoleDto(
                id=role_model.id,
                role=role_model.role,
                remark=role_model.remark,
                views=[
                    ViewDto(id=v.id, menu=v.menu, miscellaneous=v.miscellaneous, note=v.note)
                    for v in (role_model.views or [])
                ],
                permissions=[
                    PermissionDto(id=p.id, action=p.action, resource=p.resource)
                    for p in (role_model.permissions or [])
                ],
            )

        return ApiSingletonResponse(
            status="success",
            message="Retrieved role successfully.",
            data=roleDto,
        )
