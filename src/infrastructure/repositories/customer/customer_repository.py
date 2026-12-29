from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from src.domain.utils.pagination_helper import calculateOffset
from src.infrastructure.models.customer.customer_model import CustomerModel


class CustomerRepositoy:
    def __init__(self, asyn_session: AsyncSession):
        self.session = asyn_session

    async def insert_one(self, model: CustomerModel):
        self.session.add(model)
        await self.session.flush()
        await self.session.refresh(model)
        return model

    async def find_all_with_pagination(self, page: int, page_size: int, offset: int):
        stmt = (
            select(CustomerModel)
            .options(joinedload(CustomerModel.creator))
            .order_by(CustomerModel.created_at.desc())
            .offset(calculateOffset(page=page, page_size=page_size))
            .limit(page_size)
        )
        run_script = await self.session.execute(stmt)
        return run_script.scalars().all()

    async def find_one_by_id(self, customer_id: int) -> CustomerModel | None:
        stmt = (
            select(CustomerModel)
            .options(joinedload(CustomerModel.creator))
            .where(CustomerModel.id == customer_id)
        )
        run_script = await self.session.execute(stmt)
        return run_script.scalar_one_or_none()

    async def find_one_by_name(self, name: str) -> CustomerModel | None:
        stmt = select(CustomerModel).where(CustomerModel.name == name)
        run_script = await self.session.execute(stmt)
        return run_script.scalar_one_or_none()

    async def find_some_by_ids(self, customer_ids: list[int]):
        stmt = (
            select(CustomerModel)
            .where(CustomerModel.id.in_(customer_ids))
            .order_by(CustomerModel.created_at.desc())
        )
        run_script = await self.session.execute(stmt)
        return run_script.scalars().all()

    async def delete_one_by_id(self, customer_id: int):
        stmt = delete(CustomerModel).where(CustomerModel.id == customer_id)
        await self.session.execute(stmt)
        await self.session.flush()

    async def delete_any_by_ids(self, customer_ids: list[int]):
        stmt = delete(CustomerModel).where(CustomerModel.id.in_(customer_ids))
        await self.session.execute(stmt)
        await self.session.flush()
