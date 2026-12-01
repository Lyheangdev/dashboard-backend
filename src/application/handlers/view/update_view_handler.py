from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.view.update_view_command import UpdateViewCommand
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.dtos.view.view_dtos import UpdateViewDto, ViewDto
from src.infrastructure.repositories.user.user_repository import UserRepositoy
from src.infrastructure.repositories.view.view_repository import ViewRepositoy


class UpdateViewHandler:
    def __init__(
        self, async_session: AsyncSession, user_repo: UserRepositoy, view_repo: ViewRepositoy
    ):
        self.async_session = async_session
        self.view_repo = view_repo
        self.user_repo = user_repo

    async def handle(self, command: UpdateViewCommand):
        async with self.async_session.begin():
            view_model = await self.view_repo.find_view_by_id(view_id=command.view_id)

            if view_model is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="Menu not found!"
                )
            if view_model.menu == command.menu.upper():
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT, detail="Menu is already existed!"
                )

            update_dto = UpdateViewDto(
                menu=command.menu, note=command.note, miscellaneous=command.miscellaneous
            )

            filter_keys = {
                field: value
                for field, value in update_dto.model_dump(
                    exclude_unset=True, exclude_none=True
                ).items()
            }

            if len(filter_keys.keys()) == 0:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST, detail="No update field"
                )

            for field, value in filter_keys.items():
                setattr(view_model, field, str(value).upper() if field == "menu" else value)

            await self.async_session.flush()

        return ApiSingletonResponse(
            status="success",
            message="Update menu successfully.",
            data=None,
        )
