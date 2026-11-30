from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.infrastructure.models.role.role_model import RoleModel


class RoleRepository:
    def __init__(self, asyn_session: AsyncSession):
        self.session = asyn_session

    async def create_role(self, model: RoleModel) -> RoleModel | None:
        self.session.add(model)
        await self.session.flush()
        await self.session.refresh(model)
        return model

    async def get_any_roles(self):
        stmt = (
            select(RoleModel).where(RoleModel.views.any()).options(selectinload(RoleModel.views))
        )
        run_script = await self.session.execute(stmt)
        return run_script.scalars().all()

    async def get_roles(self):
        stmt = select(RoleModel)
        run_script = await self.session.execute(stmt)
        return run_script.scalars().all()

    async def get_all_roles(self):
        stmt = select(RoleModel).options(
            selectinload(RoleModel.permissions), selectinload(RoleModel.views)
        )
        run_script = await self.session.execute(stmt)
        return run_script.scalars().all()

    async def get_role_by_role_name(self, role: str) -> RoleModel | None:
        stmt = (
            select(RoleModel)
            .where(RoleModel.role == role.capitalize())
            .options(selectinload(RoleModel.permissions), selectinload(RoleModel.views))
        )
        run_script = await self.session.execute(stmt)
        return run_script.scalar_one_or_none()

    async def get_role_by_id(self, role_id) -> RoleModel | None:
        stmt = (
            select(RoleModel)
            .where(RoleModel.id == role_id)
            .options(selectinload(RoleModel.views), selectinload(RoleModel.permissions))
        )
        run_script = await self.session.execute(stmt)
        return run_script.scalar_one_or_none()

    async def delete_role_by_id(self, role_id):
        stmt = delete(RoleModel).where(RoleModel.id == role_id)
        await self.session.execute(stmt)
        await self.session.flush()

    async def delete_roles_by_ids(self, role_ids):
        stmt = delete(RoleModel).where(RoleModel.id.in_(role_ids))
        await self.session.execute(stmt)
        await self.session.flush()
