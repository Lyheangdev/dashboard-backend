from sqlalchemy.ext.asyncio import AsyncSession

from src.application.queries.view.get_views_query import GetViewsQuery
from src.domain.dtos.response_dtos import ApiCollectionResponse
from src.domain.dtos.view.view_dtos import ViewDto
from src.infrastructure.repositories.view.view_repository import ViewRepositoy


class GetViewsHandler:
    def __init__(self, async_session: AsyncSession, view_repo: ViewRepositoy):
        self.async_session = async_session
        self.view_repo = view_repo

    async def handle(self, _: GetViewsQuery):
        async with self.async_session.begin():
            views_model = await self.view_repo.find_all_without_pagination()

            views_dto = [
                ViewDto(id=v.id, menu=v.menu, note=v.note, miscellaneous=v.miscellaneous)
                for v in (views_model or [])
            ]

        return ApiCollectionResponse(
            status="success", message="Get all views successfully.", data=views_dto, metadata=None
        )
