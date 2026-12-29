from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.infrastructure.models.line_owner.line_owner_model import LineOwnerModel
from src.infrastructure.models.line_process.line_process_model import LineProcessModel


class LineOwnerRepository:
    def __init__(self, async_session: AsyncSession):
        self.session = async_session

    async def insert_one(self, model: LineOwnerModel) -> LineOwnerModel:
        self.session.add(model)
        await self.session.flush()
        await self.session.refresh(model)
        return model

    async def find_all_with_pagination(self, page_size: int, offset: int) -> list[LineOwnerModel]:
        stmt = (
            select(LineOwnerModel)
            .options(
                selectinload(LineOwnerModel.owner),
                selectinload(LineOwnerModel.line_process).selectinload(LineProcessModel.line),
                selectinload(LineOwnerModel.line_process).selectinload(LineProcessModel.process),
                selectinload(LineOwnerModel.creator),
            )
            .order_by(LineOwnerModel.created_at.desc())
            .offset(offset)
            .limit(page_size)
        )
        run_script = await self.session.execute(stmt)
        return run_script.scalars().all()

    async def find_one_by_id_and_line_process_id(
        self, owner_id: int, line_process_id: int
    ) -> LineOwnerModel | None:
        stmt = select(LineOwnerModel).where(
            LineOwnerModel.owner_id == owner_id,
            LineOwnerModel.line_process_id == line_process_id,
        )
        run_script = await self.session.execute(stmt)
        return run_script.scalar_one_or_none()

    async def find_one_by_id(
        self,
        line_owner_id: int,
    ) -> LineOwnerModel | None:
        stmt = (
            select(LineOwnerModel)
            .where(LineOwnerModel.id == line_owner_id)
            .options(
                selectinload(LineOwnerModel.owner),
                selectinload(LineOwnerModel.line_process).selectinload(LineProcessModel.line),
                selectinload(LineOwnerModel.line_process).selectinload(LineProcessModel.process),
                selectinload(LineOwnerModel.creator),
            )
        )
        run_script = await self.session.execute(stmt)
        return run_script.scalar_one_or_none()

    async def find_some_by_ids(
        self,
        line_owner_ids: list[int],
    ) -> list[LineOwnerModel]:
        stmt = (
            select(LineOwnerModel)
            .where(LineOwnerModel.id.in_(line_owner_ids))
            .order_by(LineOwnerModel.created_at.desc())
        )
        run_script = await self.session.execute(stmt)
        return run_script.scalars().all()

    async def delete_one_by_id(self, line_owner_id: int) -> None:
        stmt = delete(LineOwnerModel).where(LineOwnerModel.id == line_owner_id)
        await self.session.execute(stmt)
        await self.session.flush()

    async def delete_any_by_ids(
        self,
        line_owner_ids: list[int],
    ) -> None:
        stmt = delete(LineOwnerModel).where(LineOwnerModel.id.in_(line_owner_ids))
        await self.session.execute(stmt)
        await self.session.flush()
