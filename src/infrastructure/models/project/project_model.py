from typing import TYPE_CHECKING

from sqlalchemy import INTEGER, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.infrastructure.models.core.timestamp_model import TimestampModel

if TYPE_CHECKING:
    from src.infrastructure.models.customer.customer_model import CustomerModel
    from src.infrastructure.models.output.output_model import OutputModel
    from src.infrastructure.models.user.user_model import UserModel
    from src.infrastructure.models.workorder.workorder_model import WorkorderModel


class ProjectModel(TimestampModel):
    __tablename__ = "project"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True,
        index=True,
    )

    creator_id: Mapped[int] = mapped_column(
        ForeignKey("internal_user.id", ondelete="SET NULL"),
        nullable=True,
    )

    customer_id: Mapped[int | None] = mapped_column(
        ForeignKey("customer.id", ondelete="SET NULL"),
        nullable=True,
    )

    name: Mapped[str] = mapped_column(
        String(150),
        unique=True,
        nullable=False,
    )

    unit_per_hour: Mapped[int] = mapped_column(INTEGER, nullable=False, comment="UPH")

    note: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    workorders: Mapped[list["WorkorderModel"]] = relationship(
        back_populates="project", passive_deletes=True
    )
    customer: Mapped["CustomerModel | None"] = relationship(back_populates="projects")
    outputs: Mapped[list["OutputModel"]] = relationship(
        back_populates="project", passive_deletes=True
    )
    creator: Mapped["UserModel"] = relationship(uselist=False)
