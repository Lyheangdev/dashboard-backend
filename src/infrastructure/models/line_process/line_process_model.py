from typing import TYPE_CHECKING

from sqlalchemy import INTEGER, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.infrastructure.models.core.timestamp_model import TimestampModel

if TYPE_CHECKING:
    from src.infrastructure.models.line.line_model import LineModel
    from src.infrastructure.models.process.process_model import ProcessModel
    from src.infrastructure.models.user.user_model import UserModel


class LineProcessModel(TimestampModel):
    __tablename__ = "line_process"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)

    process_id: Mapped[int | None] = mapped_column(
        ForeignKey("process.id", ondelete="SET NULL"), nullable=True, unique=True
    )

    line_id: Mapped[int | None] = mapped_column(
        ForeignKey("line.id", ondelete="SET NULL"), nullable=True, unique=True
    )

    creator_id: Mapped[int | None] = mapped_column(
        ForeignKey("internal_user.id", ondelete="SET NULL"),
        nullable=False,
    )

    status: Mapped[int | None] = mapped_column(INTEGER, nullable=True, index=True)
    remark: Mapped[str | None] = mapped_column(String(255), nullable=True)

    line: Mapped["LineModel | None"] = relationship(uselist=False)
    process: Mapped["ProcessModel | None"] = relationship(uselist=False)
    creator: Mapped["UserModel"] = relationship(foreign_keys=[creator_id], uselist=False)
