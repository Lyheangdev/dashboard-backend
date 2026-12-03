from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.infrastructure.models.line_owner.line_owner_model import LineOwnerModel
from src.infrastructure.models.line_process.line_process_model import LineProcessModel


class LineOwnerRepository:
    def __init__(self, async_session: AsyncSession):
        self.session = async_session

    # Create line owner
    async def create_line_owner(self, model: LineOwnerModel) -> LineOwnerModel:
        self.session.add(model)
        await self.session.flush()
        await self.session.refresh(model)
        return model

    # Find all line owners
    async def find_all_line_owners(self, page_size: int, offset: int) -> list[LineOwnerModel]:
        stmt = (
            select(LineOwnerModel)
            .options(
                selectinload(LineOwnerModel.owner),
                selectinload(LineOwnerModel.line_process).selectinload(LineProcessModel.line),
                selectinload(LineOwnerModel.line_process).selectinload(LineProcessModel.process),
            )
            .offset(offset)
            .limit(page_size)
        )
        return (await self.session.scalars(stmt)).all()

    # Find line owner by ID
    async def find_line_owner_by_owner_and_line_process(
        self, owner_id: int, line_process_id: int
    ) -> LineOwnerModel | None:
        return await self.session.scalar(
            select(LineOwnerModel).where(
                LineOwnerModel.owner_id == owner_id,
                LineOwnerModel.line_process_id == line_process_id,
            )
        )

    # Find line owner by id
    async def find_line_owner_by_id(
        self,
        line_owner_id: int,
    ) -> LineOwnerModel | None:
        return await self.session.scalar(
            select(LineOwnerModel)
            .where(LineOwnerModel.id == line_owner_id)
            .options(
                selectinload(LineOwnerModel.owner),
                selectinload(LineOwnerModel.line_process).selectinload(LineProcessModel.line),
                selectinload(LineOwnerModel.line_process).selectinload(LineProcessModel.process),
            )
        )

    # Find line owners by IDs
    async def find_any_line_owners_by_ids(
        self,
        line_owner_ids: list[int],
    ) -> list[LineOwnerModel]:
        stmt = select(LineOwnerModel).where(LineOwnerModel.id.in_(line_owner_ids))
        return (await self.session.scalars(stmt)).all()

    # Delete line owner by ID
    async def delete_line_owner_by_id(self, line_owner_id: int) -> None:
        await self.session.execute(
            delete(LineOwnerModel).where(LineOwnerModel.id == line_owner_id)
        )
        await self.session.flush()

    # Delete line owners by IDs
    async def delete_any_line_owners_by_ids(
        self,
        line_owner_ids: list[int],
    ) -> None:
        await self.session.execute(
            delete(LineOwnerModel).where(LineOwnerModel.id.in_(line_owner_ids))
        )
        await self.session.flush()
