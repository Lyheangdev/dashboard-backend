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
