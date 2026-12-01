from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.view.add_view_to_role_command import AddViewToRoleCommand
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.infrastructure.repositories.role.role_repository import RoleRepository
from src.infrastructure.repositories.view.view_repository import ViewRepositoy


class AddViewToRoleHandler:
    def __init__(
        self, async_session: AsyncSession, role_repo: RoleRepository, view_repo: ViewRepositoy
    ):
        self.async_session = async_session
        self.view_repo = view_repo
        self.role_repo = role_repo

    async def handle(self, command: AddViewToRoleCommand):
        async with self.async_session.begin():
            role_model = await self.role_repo.find_role_by_id(role_id=command.role_id)

            if role_model is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="Role not found!"
                )

            for view_id in command.view_ids:
                is_already_exist = any(view.id == view_id for view in (role_model.views or []))
                if is_already_exist:
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail="Some menus is already existed!",
                    )

            views_model = await self.view_repo.find_any_views_by_ids(view_ids=command.view_ids)

            if len(views_model) == 0:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Not found any menus which attempt to create!",
                )

            role_model.views.extend(views_model)
            await self.async_session.flush()

        return ApiSingletonResponse(
            status="success", message="Add some views to role successfully"
        )
