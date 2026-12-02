from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.infrastructure.models.core.timestamp_model import TimestampModel

if TYPE_CHECKING:
    from src.infrastructure.models.line_process.line_process_model import LineProcessModel
    from src.infrastructure.models.user.user_model import UserModel


class LineOwnerModel(TimestampModel):
    __tablename__ = "line_owner"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)

    line_process_id: Mapped[int | None] = mapped_column(
        ForeignKey("line_process.id", ondelete="SET NULL"),
        nullable=True,
    )

    owner_id: Mapped[int | None] = mapped_column(
        ForeignKey("internal_user.id", ondelete="SET NULL"),
        nullable=True,
    )

    creator_id: Mapped[int] = mapped_column(
        ForeignKey("internal_user.id", ondelete="SET NULL"),
        nullable=False,
    )

    remark: Mapped[str] = mapped_column(String(255), nullable=True)

    line_process: Mapped["LineProcessModel | None"] = relationship(uselist=False)
    owner: Mapped["UserModel | None"] = relationship(foreign_keys=[owner_id], uselist=False)
    creator: Mapped["UserModel"] = relationship(foreign_keys=[creator_id], uselist=False)
