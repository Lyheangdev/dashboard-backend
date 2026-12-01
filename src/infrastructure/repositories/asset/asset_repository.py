from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.infrastructure.models.asset.asset_model import AssetModel


class AssetRepositoy:
    def __init__(self, asyn_session: AsyncSession):
        self.session = asyn_session

    # @! Find asset by id
    async def find_asset_by_id(self, asset_id: int) -> AssetModel | None:
        stmt = select(AssetModel).where(AssetModel.id == asset_id)
        run_script = await self.session.execute(stmt)
        return run_script.scalar_one_or_none()

    # @! Find all assets
    async def find_all_assets(self):
        stmt = select(AssetModel)
        run_script = await self.session.execute(stmt)
        return run_script.scalars().all()

    # @! Create asset
    async def create_asset(self, model: AssetModel):
        self.session.add(model)
        await self.session.flush()
        await self.session.refresh(model)
        return model

    # @! Delete asset by id
    async def delete_asset_by_id(self, asset_id: int):
        stmt = delete(AssetModel).where(AssetModel.id == asset_id)
        await self.session.execute(stmt)
        await self.session.flush()
