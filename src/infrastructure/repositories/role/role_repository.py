from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.infrastructure.models.role.role_model import RoleModel


class RoleRepository:
    def __init__(self, asyn_session: AsyncSession):
        self.session = asyn_session

    # @! Create role
    async def create_role(self, model: RoleModel) -> RoleModel | None:
        self.session.add(model)
        await self.session.flush()
        await self.session.refresh(model)
        return model

    # @! Find any roles that contains views
    async def find_any_roles_contain_views(self):
        stmt = (
            select(RoleModel).where(RoleModel.views.any()).options(selectinload(RoleModel.views))
        )
        run_script = await self.session.execute(stmt)
        return run_script.scalars().all()

    # @! Find all roles
    async def find_all_pure_roles(self):
        stmt = select(RoleModel)
        run_script = await self.session.execute(stmt)
        return run_script.scalars().all()

    # @! Find all roles contain permissions
    async def find_all_roles_contain_permissions(self):
        stmt = select(RoleModel).options(
            selectinload(RoleModel.permissions), selectinload(RoleModel.views)
        )
        run_script = await self.session.execute(stmt)
        return run_script.scalars().all()

    # @! Find role by role name
    async def find_role_by_name(self, role: str) -> RoleModel | None:
        stmt = (
            select(RoleModel)
            .where(RoleModel.role == role.capitalize())
            .options(selectinload(RoleModel.permissions), selectinload(RoleModel.views))
        )
        run_script = await self.session.execute(stmt)
        return run_script.scalar_one_or_none()

    # @! Find role by id
    async def find_role_by_id(self, role_id) -> RoleModel | None:
        stmt = (
            select(RoleModel)
            .where(RoleModel.id == role_id)
            .options(selectinload(RoleModel.views), selectinload(RoleModel.permissions))
        )
        run_script = await self.session.execute(stmt)
        return run_script.scalar_one_or_none()

    # @! Delete role by id
    async def delete_role_by_id(self, role_id):
        stmt = delete(RoleModel).where(RoleModel.id == role_id)
        await self.session.execute(stmt)
        await self.session.flush()

    # @! Delete any roles by ids
    async def delete_any_roles_by_ids(self, role_ids):
        stmt = delete(RoleModel).where(RoleModel.id.in_(role_ids))
        await self.session.execute(stmt)
        await self.session.flush()
