from typing import TYPE_CHECKING

from sqlalchemy import INTEGER, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.infrastructure.models.core.timestamp_model import TimestampModel

if TYPE_CHECKING:
    from src.infrastructure.models.user.user_model import UserModel
    from src.infrastructure.models.workorder.workorder_model import WorkorderModel


class JoborderModel(TimestampModel):
    __tablename__ = "joborder"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True,
        index=True,
    )

    creator_id: Mapped[int] = mapped_column(
        ForeignKey("internal_user.id", ondelete="SET NULL"),
        nullable=True,
    )

    workorder_id: Mapped[int] = mapped_column(
        ForeignKey("workorder.id", ondelete="CASCADE"),
        nullable=False,
    )

    code: Mapped[str] = mapped_column(
        String(150),
        unique=True,
        nullable=False,
    )

    status: Mapped[int] = mapped_column(INTEGER, index=True)

    note: Mapped[str] = mapped_column(
        String(255),
        nullable=True,
    )

    workorder: Mapped["WorkorderModel"] = relationship(uselist=False, back_populates="joborders")
    creator: Mapped["UserModel"] = relationship(uselist=False)
