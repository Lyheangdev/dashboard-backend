from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.utils.pagination_helper import calculateOffset
from src.infrastructure.models.customer.customer_model import CustomerModel


class CustomerRepositoy:
    def __init__(self, asyn_session: AsyncSession):
        self.session = asyn_session

    # @! Create customer
    async def create_customer(self, model: CustomerModel):
        self.session.add(model)
        await self.session.flush()
        await self.session.refresh(model)
        return model

    # @! Find all customeres
    async def find_all_customeres(self, page: int, page_size: int, offset: int):
        stmt = (
            select(CustomerModel)
            .offset(calculateOffset(page=page, page_size=page_size))
            .limit(page_size)
        )
        run_script = await self.session.execute(stmt)
        return run_script.scalars().all()

    # !@ Find customer by id
    async def find_customer_by_id(self, customer_id: int) -> CustomerModel | None:
        stmt = select(CustomerModel).where(CustomerModel.id == customer_id)
        run_script = await self.session.execute(stmt)
        return run_script.scalar_one_or_none()

    # !@ Find customer by name
    async def find_customer_by_name(self, name: str) -> CustomerModel | None:
        stmt = select(CustomerModel).where(CustomerModel.name == name)
        run_script = await self.session.execute(stmt)
        return run_script.scalar_one_or_none()

    # !@ Find anay customeres by ids
    async def find_any_customeres_by_ids(self, customer_ids: list[int]):
        stmt = select(CustomerModel).where(CustomerModel.id.in_(customer_ids))
        run_script = await self.session.execute(stmt)
        return run_script.scalars().all()

    # !@ Delete customer by id
    async def delete_customer_by_id(self, customer_id: int):
        stmt = delete(CustomerModel).where(CustomerModel.id == customer_id)
        await self.session.execute(stmt)
        await self.session.flush()

    # !@ Delete any customeres by ids
    async def delete_any_customeres_by_ids(self, customer_ids: list[int]):
        stmt = delete(CustomerModel).where(CustomerModel.id.in_(customer_ids))
        await self.session.execute(stmt)
        await self.session.flush()
