from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.view.delete_view_command import DeleteViewCommand
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.dtos.view.view_dtos import ViewDto
from src.infrastructure.repositories.user.user_repository import UserRepositoy
from src.infrastructure.repositories.view.view_repository import ViewRepositoy


class DeleteViewHandler:
    def __init__(self, async_session: AsyncSession, view_repo: ViewRepositoy):
        self.async_session = async_session
        self.view_repo = view_repo

    async def handle(self, command: DeleteViewCommand):
        async with self.async_session.begin():
            view_model = await self.view_repo.get_views_by_id(view_id=command.view_id)

            if view_model is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="View not found!"
                )

            await self.async_session.delete(view_model)
            await self.async_session.flush()

        return ApiSingletonResponse(status="success", message="Delete successfully.", data=None)
