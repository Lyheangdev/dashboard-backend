from sqlalchemy import and_, delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.infrastructure.models.permission.permission_model import PermissionModel


class PermissionRepositoy:
    def __init__(self, asyn_session: AsyncSession):
        self.session = asyn_session

    async def get_permission_by_id(self, permission_id: int) -> PermissionModel | None:
        stmt = select(PermissionModel).where(PermissionModel.id == permission_id)
        run_script = await self.session.execute(stmt)
        return run_script.scalar_one_or_none()

    async def get_permission_by_ids(self, permission_ids: list[int]):
        stmt = select(PermissionModel).where(PermissionModel.id.in_(permission_ids))
        run_script = await self.session.execute(stmt)
        return run_script.scalars().all()

    async def find_permission_by_resouce_action(
        self, resource: str, action: str
    ) -> PermissionModel | None:
        stmt = select(PermissionModel).where(
            and_(PermissionModel.resource == resource, PermissionModel.action == action)
        )
        run_script = await self.session.execute(stmt)
        return run_script.scalar_one_or_none()

    async def get_all_permissions(self):
        stmt = select(PermissionModel).limit(500)
        run_script = await self.session.execute(stmt)
        return run_script.scalars().all()

    async def create_permission(self, model: PermissionModel):
        self.session.add(model)
        await self.session.flush()
        await self.session.refresh(model)
        return model

    async def delete_permission_by_id(self, permission_id: int):
        stmt = delete(PermissionModel).where(PermissionModel.id == permission_id)
        await self.session.execute(stmt)
        await self.session.flush()

    async def delete_permisions_by_ids(self, permission_ids: list[int]):
        stmt = delete(PermissionModel).where(PermissionModel.id.in_(permission_ids))
        await self.session.execute(stmt)
        await self.session.flush()
