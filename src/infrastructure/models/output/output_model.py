from datetime import date, datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import Date, DateTime, ForeignKey, Numeric, SmallInteger, String, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.infrastructure.models.core.timestamp_model import TimestampModel

if TYPE_CHECKING:
    from src.infrastructure.models.defection_info.defection_info_model import DefectionInfoModel
    from src.infrastructure.models.downtime_info.downtime_info_model import DowntimeInfoModel
    from src.infrastructure.models.joborder.joborder_model import JoborderModel
    from src.infrastructure.models.line_process.line_process_model import LineProcessModel
    from src.infrastructure.models.location.location_model import LocationModel
    from src.infrastructure.models.process.process_model import ProcessModel
    from src.infrastructure.models.project.project_model import ProjectModel
    from src.infrastructure.models.user.user_model import UserModel
    from src.infrastructure.models.workorder.workorder_model import WorkorderModel


class OutputModel(TimestampModel):
    __tablename__ = "output"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True,
        index=True,
    )

    creator_id: Mapped[int] = mapped_column(
        ForeignKey("internal_user.id", ondelete="SET NULL"),
        nullable=True,
    )

    process_id: Mapped[int] = mapped_column(
        ForeignKey("process.id", ondelete="SET NULL"),
        nullable=True,
    )

    workorder_id: Mapped[int] = mapped_column(
        ForeignKey("workorder.id", ondelete="SET NULL"),
        nullable=True,
    )

    project_id: Mapped[int] = mapped_column(
        ForeignKey("project.id", ondelete="SET NULL"),
        nullable=True,
    )

    joborder_id: Mapped[int] = mapped_column(
        ForeignKey("joborder.id", ondelete="SET NULL"),
        nullable=True,
    )

    downtime_info_id: Mapped[int] = mapped_column(
        ForeignKey("downtime_info.id", ondelete="SET NULL"),
        nullable=True,
    )

    defection_info_id: Mapped[int] = mapped_column(
        ForeignKey("defection_info.id", ondelete="SET NULL"),
        nullable=True,
    )

    location_id: Mapped[int] = mapped_column(
        ForeignKey("location.id", ondelete="SET NULL"),
        nullable=True,
    )

    line_process_id: Mapped[int] = mapped_column(
        ForeignKey("line_process.id", ondelete="SET NULL"),
        nullable=True,
    )

    shift: Mapped[int] = mapped_column(SmallInteger(), nullable=False, index=True)

    start_datetime: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        index=True,
    )

    status: Mapped[int | None] = mapped_column(SmallInteger(), nullable=True, index=True)

    end_datetime: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, index=True
    )

    publish_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
        index=True,
    )

    cycle_time: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False,
        default=Decimal("0.00"),
        server_default=text("0.00"),
    )

    operation_ratio: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False,
        default=Decimal("0.00"),
        server_default=text("0.00"),
    )

    output_actual: Mapped[int] = mapped_column(SmallInteger(), nullable=False, index=True)

    output_yield: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        index=True,
        nullable=False,
        default=Decimal("0.00"),
        server_default=text("0.00"),
    )

    downtime_minutes: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False,
        default=Decimal("0.00"),
        server_default=text("0.00"),
    )

    defect_qty: Mapped[int] = mapped_column(
        SmallInteger(),
        nullable=False,
        default=0,
        server_default=text("0"),
    )

    remark: Mapped[str] = mapped_column(
        String(255),
        nullable=True,
    )

    process: Mapped["ProcessModel | None"] = relationship(uselist=False)
    workorder: Mapped["WorkorderModel | None"] = relationship(uselist=False)
    joborder: Mapped["JoborderModel | None"] = relationship(uselist=False)
    project: Mapped["ProjectModel | None"] = relationship(uselist=False)
    downtime_info: Mapped["DowntimeInfoModel | None"] = relationship(uselist=False)
    defection_info: Mapped["DefectionInfoModel | None"] = relationship(uselist=False)
    location: Mapped["LocationModel | None"] = relationship(uselist=False)
    line_process: Mapped["LineProcessModel | None"] = relationship(uselist=False)
    creator: Mapped["UserModel"] = relationship(uselist=False)
