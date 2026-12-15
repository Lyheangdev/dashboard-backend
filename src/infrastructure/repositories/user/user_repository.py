from typing import Sequence, TypedDict

from sqlalchemy import delete, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from sqlalchemy.orm.attributes import InstrumentedAttribute

from src.domain.dtos.user.user_dtos import UserSortByField
from src.domain.enums.sorting_enum import ESortOrder
from src.infrastructure.models.role.role_model import RoleModel
from src.infrastructure.models.user.user_model import UserModel

# Check whether exists sort field
sort_fields: dict[UserSortByField, InstrumentedAttribute] = {
    "created_at": UserModel.created_at,
    "email": UserModel.email,
}


class UserSearchResult(TypedDict):
    users: Sequence[UserModel]
    total: int


class UserRepositoy:
    def __init__(self, asyn_session: AsyncSession):
        self.session = asyn_session

    # @! Find any users that contain at least one role
    async def find_any_users_contain_role(self, role_id: int, page_size: int, offset: int):
        stmt = select(UserModel)

        if role_id is None:
            stmt = stmt.where(UserModel.roles.any())

        stmt_load_role_permissions = (
            selectinload(UserModel.roles).selectinload(RoleModel.permissions)
            if role_id is None
            else selectinload(UserModel.roles.and_(RoleModel.id == role_id)).selectinload(
                RoleModel.permissions
            )
        )
        stmt = stmt.offset(offset=offset).limit(page_size)

        if role_id is not None:
            stmt = stmt.where(UserModel.roles.any(RoleModel.id == role_id))

        stmt = stmt.options(stmt_load_role_permissions)
        runscript = await self.session.execute(stmt)
        return runscript.scalars().all()

    # @! Find all users with complex query filtering
    async def find_all_users_with_filter(
        self,
        user_id: int,
        is_superadmin: bool,
        is_banned: bool,
        status: int,
        search: str | None,
        sort_by: str,
        order_by: ESortOrder,
        page_size: int,
        offset: int,
    ) -> UserSearchResult:  # type: ignore
        stmt = (
            select(UserModel)
            if is_superadmin
            else select(UserModel).where(UserModel.created_by_id == user_id)
        )

        aggregate_stmt = (
            select(func.count(UserModel.id))
            if is_superadmin
            else select(func.count(UserModel.id)).where(UserModel.created_by_id == user_id)
        )

        if search is not None:
            stmt = stmt.where(
                or_(UserModel.email.ilike(f"%{search}%"), (UserModel.code.ilike(f"%{search}%")))
            )
            aggregate_stmt = aggregate_stmt.where(UserModel.email.ilike(f"%{search}%"))

        if is_banned is not None:
            stmt = stmt.where(UserModel.isBanned == is_banned)
            aggregate_stmt = aggregate_stmt.where(UserModel.isBanned == is_banned)

        if status is not None:
            stmt = stmt.where(UserModel.status == status)
            aggregate_stmt = aggregate_stmt.where(UserModel.status == status)

        # * Prepare sort field
        sort_by = sort_fields.get(sort_by)

        if sort_by is not None:
            sort_by = (
                sort_by.desc()
                if order_by is not None and order_by == ESortOrder.DESC
                else sort_by.asc()
            )
            stmt = stmt.order_by(sort_by)
        else:
            stmt = stmt.order_by(UserModel.created_at.desc())

            # * Prepare pagination
        stmt = (
            stmt.offset(offset=offset)
            .limit(page_size)
            .options(selectinload(UserModel.roles))
            .options(selectinload(UserModel.asset))
            .options(selectinload(UserModel.creator))
        )

        result_set = await self.session.execute(stmt)
        users = result_set.scalars().all()
        aggregate_result_set = await self.session.execute(aggregate_stmt)
        total = aggregate_result_set.scalar_one()

        return {
            "users": users,
            "total": total,
        }

    # @! Find all pure users
    async def find_all_pure_users(self):
        stmt = select(UserModel)
        submit_script = await self.session.execute(stmt)
        return submit_script.scalars().all()

    # @! find user by code
    async def find_user_by_code(self, code: str) -> UserModel | None:
        stmt = (
            select(UserModel)
            .where(UserModel.code == code)
            .options(
                selectinload(UserModel.roles).selectinload(RoleModel.permissions),
                selectinload(UserModel.roles).selectinload(RoleModel.views),
                selectinload(UserModel.asset),
            )
        )
        submit_script = await self.session.execute(stmt)
        return submit_script.scalar_one_or_none()

    # @! find user by email
    async def find_user_by_email(self, email: str) -> UserModel | None:
        stmt = (
            select(UserModel)
            .where(UserModel.email == email)
            .options(
                selectinload(UserModel.roles).selectinload(RoleModel.permissions),
                selectinload(UserModel.roles).selectinload(RoleModel.views),
                selectinload(UserModel.asset),
            )
        )
        submit_script = await self.session.execute(stmt)
        return submit_script.scalar_one_or_none()

    # @! find user by id
    async def find_user_by_id(self, id: int) -> UserModel | None:
        stmt = (
            select(UserModel)
            .where(UserModel.id == id)
            .options(
                selectinload(UserModel.roles).selectinload(RoleModel.permissions),
                selectinload(UserModel.roles).selectinload(RoleModel.views),
                selectinload(UserModel.asset),
            )
        )
        submit_script = await self.session.execute(stmt)
        return submit_script.scalar_one_or_none()

    # @! Delete any users by ids
    async def delete_any_users_by_ids(self, user_ids: int):
        stmt = delete(UserModel).where(UserModel.id.in_(user_ids))
        await self.session.execute(stmt)
        await self.session.flush()

    # @! Create user
    async def create_user(self, model: UserModel) -> UserModel | None:
        self.session.add(model)
        await self.session.flush()
        await self.session.refresh(model)
        return model
