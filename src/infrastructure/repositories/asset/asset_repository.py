from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.infrastructure.models.asset.asset_model import AssetModel


class AssetRepositoy:
    def __init__(self, asyn_session: AsyncSession):
        self.session = asyn_session

    async def insert_one(self, model: AssetModel):
        self.session.add(model)
        await self.session.flush()
        await self.session.refresh(model)
        return model

    async def find_all_without_pagination(self):
        stmt = select(AssetModel).order_by(AssetModel.created_at.desc())
        run_script = await self.session.execute(stmt)
        return run_script.scalars().all()

    async def find_one_by_id(self, asset_id: int) -> AssetModel | None:
        stmt = select(AssetModel).where(AssetModel.id == asset_id)
        run_script = await self.session.execute(stmt)
        return run_script.scalar_one_or_none()

    async def delete_one_by_id(self, asset_id: int):
        stmt = delete(AssetModel).where(AssetModel.id == asset_id)
        await self.session.execute(stmt)
        await self.session.flush()
