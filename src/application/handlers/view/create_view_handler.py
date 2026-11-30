from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.view.create_view_command import CreateViewCommand
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.infrastructure.models.view.view_model import ViewModel
from src.infrastructure.repositories.view.view_repository import ViewRepositoy


class CreateViewHandler:
    def __init__(self, async_session: AsyncSession, view_repo: ViewRepositoy):
        self.async_session = async_session
        self.view_repo = view_repo

    async def handle(self, command: CreateViewCommand):
        async with self.async_session.begin():
            view_model = await self.view_repo.find_view_by_menu(menu=command.menu)

            if view_model is not None:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT, detail="Menu is already existed!"
                )

            view_new_model = ViewModel()
            view_new_model.menu = command.menu.upper()
            view_new_model.note = command.note
            view_new_model.miscellaneous = command.miscellaneous

            await self.view_repo.create_view(model=view_new_model)

        return ApiSingletonResponse(
            status="success",
            message="Create menu successfully.",
            data=None,
        )
