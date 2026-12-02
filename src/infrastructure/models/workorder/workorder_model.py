from typing import TYPE_CHECKING

from sqlalchemy import INTEGER, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.infrastructure.models.core.timestamp_model import TimestampModel

if TYPE_CHECKING:
    from src.infrastructure.models.joborder.joborder_model import JoborderModel
    from src.infrastructure.models.project.project_model import ProjectModel
    from src.infrastructure.models.user.user_model import UserModel


class WorkorderModel(TimestampModel):
    __tablename__ = "workorder"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True,
        index=True,
    )

    creator_id: Mapped[int] = mapped_column(
        ForeignKey("internal_user.id", ondelete="SET NULL"),
        nullable=True,
    )

    project_id: Mapped[int | None] = mapped_column(
        ForeignKey("project.id", ondelete="SET NULL"),
        nullable=True,
    )

    code: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False,
    )

    status: Mapped[int | None] = mapped_column(INTEGER, nullable=True, index=True)

    note: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    joborders: Mapped[list["JoborderModel"]] = relationship(
        back_populates="workorder", passive_deletes=True
    )
    project: Mapped["ProjectModel | None"] = relationship(back_populates="workorders")
    creator: Mapped["UserModel"] = relationship(uselist=False)
