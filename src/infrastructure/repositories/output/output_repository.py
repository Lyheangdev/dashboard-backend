from datetime import date

from sqlalchemy import and_, delete, func, literal, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.domain.enums.api_entities.api_shift_entiry_enum import EShift
from src.infrastructure.models.joborder.joborder_model import JoborderModel
from src.infrastructure.models.line_process.line_process_model import LineProcessModel
from src.infrastructure.models.output.output_model import OutputModel
from src.infrastructure.models.process.process_model import ProcessModel
from src.infrastructure.models.workorder.workorder_model import WorkorderModel


class OutputRepository:
    def __init__(self, async_session: AsyncSession):
        self.session = async_session

    async def analyse_summary_all_area_yields(self, today: date):
        shifts = (
            select(literal(1).label("shift"))
            .union_all(select(literal(2).label("shift")))
            .subquery()
        )

        stmt = (
            select(
                ProcessModel.id.label("process_id"),
                ProcessModel.process.label("process_name"),
                shifts.c.shift.label("shift"),
                func.coalesce(func.avg(OutputModel.output_yield), 0).label("overall_yield"),
            )
            .select_from(ProcessModel)
            .join(shifts, literal(True))
            .outerjoin(
                OutputModel,
                and_(
                    OutputModel.process_id == ProcessModel.id,
                    OutputModel.shift == shifts.c.shift,
                    OutputModel.publish_date == today,
                ),
            )
            .group_by(ProcessModel.id, ProcessModel.process, shifts.c.shift)
            .order_by(ProcessModel.id, shifts.c.shift)
        )

        run_script = await self.session.execute(stmt)
        return run_script.all()

    async def inset_one(self, model: OutputModel) -> OutputModel:
        self.session.add(model)
        await self.session.flush()
        await self.session.refresh(model)
        return model

    async def find_some_by_params(
        self, line_process_ids: list[int], today: date, shift: int = EShift.DAY_SHIFT
    ):
        stmt = (
            select(OutputModel)
            .distinct(OutputModel.line_process_id)
            .where(
                OutputModel.line_process_id.in_(line_process_ids),
                OutputModel.publish_date == today,
                OutputModel.shift == shift,
            )
            .options(
                selectinload(OutputModel.process),
                selectinload(OutputModel.project),
                selectinload(OutputModel.workorder),
                selectinload(OutputModel.joborder),
                selectinload(OutputModel.line_process).selectinload(LineProcessModel.line),
                selectinload(OutputModel.line_process).selectinload(LineProcessModel.process),
            )
            .order_by(OutputModel.line_process_id, OutputModel.created_at.desc())
        )

        run_script = await self.session.execute(stmt)
        return run_script.scalars().all()

    async def find_all_with_pagination(
        self,
        page_size: int,
        offset: int,
        search: str | None,
        project_id: int | None,
        process_id: int | None,
        line_process_id: int | None,
        publish_date: date | None,
        shift: int | None,
        workorder_id: int | None,
        joborder_id: int | None,
        output_yield: int | None,
        status: int | None,
    ) -> tuple[list[OutputModel], int]:
        # build dynamic filter
        filters = []

        if search is not None:
            filters.append(
                or_(
                    OutputModel.workorder.has(WorkorderModel.code.ilike(f"%{search}%")),
                    OutputModel.joborder.has(JoborderModel.code.ilike(f"%{search}%")),
                )
            )

        if project_id is not None:
            filters.append(OutputModel.project_id == project_id)

        if process_id is not None:
            filters.append(OutputModel.process_id == process_id)

        if line_process_id is not None:
            filters.append(OutputModel.line_process_id == line_process_id)

        if workorder_id is not None:
            filters.append(OutputModel.workorder_id == workorder_id)

        if joborder_id is not None:
            filters.append(OutputModel.joborder_id == joborder_id)

        if shift is not None:
            filters.append(OutputModel.shift == shift)

        if output_yield is not None:
            filters.append(OutputModel.output_yield >= output_yield)

        if status is not None:
            filters.append(OutputModel.status == status)

        if publish_date is not None:
            filters.append(OutputModel.publish_date == publish_date)

        # Build dynamic query
        query_stmt = (
            select(OutputModel)
            .where(*filters)
            .options(
                selectinload(OutputModel.process),
                selectinload(OutputModel.project),
                selectinload(OutputModel.workorder),
                selectinload(OutputModel.joborder),
                selectinload(OutputModel.line_process).selectinload(LineProcessModel.line),
                selectinload(OutputModel.line_process).selectinload(LineProcessModel.process),
            )
            .order_by(OutputModel.created_at.desc())
            .offset(offset=offset)
            .limit(page_size)
        )

        # Build dynamic aggregation
        query_aggregate_stmt = select(func.count(OutputModel.id)).where(*filters)

        # Execute scripts
        run_outputs_sql_script = await self.session.execute(query_stmt)
        run_output_aggr_sql_script = await self.session.execute(query_aggregate_stmt)

        outputs = run_outputs_sql_script.scalars().all()
        total = run_output_aggr_sql_script.scalar() or 0

        return (outputs, total)

    async def find_one_by_id(self, output_id: int) -> OutputModel | None:
        stmt = (
            select(OutputModel)
            .options(
                selectinload(OutputModel.process),
                selectinload(OutputModel.project),
                selectinload(OutputModel.workorder),
                selectinload(OutputModel.joborder),
                selectinload(OutputModel.line_process).selectinload(LineProcessModel.line),
                selectinload(OutputModel.line_process).selectinload(LineProcessModel.process),
            )
            .where(OutputModel.id == output_id)
        )
        run_script = await self.session.execute(stmt)
        return run_script.scalar_one_or_none()

    async def find_one_by_params(self, process_id: int, wo_id: int) -> OutputModel | None:
        stmt = select(OutputModel).where(
            OutputModel.process_id == process_id,
            OutputModel.workorder_id == wo_id,
        )
        run_script = await self.session.execute(stmt)
        return run_script.scalar_one_or_none()

    async def find_some_by_ids(self, output_ids: list[int]) -> list[OutputModel]:
        stmt = (
            select(OutputModel)
            .where(OutputModel.id.in_(output_ids))
            .order_by(OutputModel.created_at.desc())
        )
        run_script = await self.session.execute(stmt)
        return run_script.scalars().all()

    async def delete_one_by_id(self, output_id: int) -> None:
        stmt = delete(OutputModel).where(OutputModel.id == output_id)
        await self.session.execute(stmt)
        await self.session.flush()

    async def delete_any_by_ids(self, output_ids: list[int]) -> None:
        stmt = delete(OutputModel).where(OutputModel.id.in_(output_ids))
        await self.session.execute(stmt)
        await self.session.flush()
