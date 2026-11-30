from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.infrastructure.models.view.view_model import ViewModel


class ViewRepositoy:
    def __init__(self, asyn_session: AsyncSession):
        self.session = asyn_session

    async def get_all_views(self):
        stmt = select(ViewModel)
        run_script = await self.session.execute(stmt)
        return run_script.scalars().all()

    async def get_views_by_ids(self, view_ids: list[int]):
        stmt = select(ViewModel).where(ViewModel.id.in_(view_ids))
        run_script = await self.session.execute(stmt)
        return run_script.scalars().all()

    async def get_views_by_id(self, view_id: int) -> ViewModel | None:
        stmt = select(ViewModel).where(ViewModel.id == view_id)
        run_script = await self.session.execute(stmt)
        return run_script.scalar_one_or_none()

    async def find_view_by_menu(self, menu: str) -> ViewModel | None:
        stmt = select(ViewModel).where(ViewModel.menu == menu.upper())
        run_script = await self.session.execute(stmt)
        return run_script.scalar_one_or_none()

    async def create_view(self, model: ViewModel) -> ViewModel | None:
        self.session.add(model)
        await self.session.flush()
        await self.session.refresh(model)
        return model
