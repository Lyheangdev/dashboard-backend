from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.infrastructure.models.core.timestamp_model import TimestampModel

if TYPE_CHECKING:
    from src.infrastructure.models.user.user_model import UserModel


class DefectionInfoModel(TimestampModel):
    __tablename__ = "defection_info"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    mode: Mapped[str] = mapped_column(String(255), nullable=True, default=None, unique=True)

    note: Mapped[str] = mapped_column(String(255), nullable=True, default=None)
    creator_id: Mapped[int] = mapped_column(
        ForeignKey("internal_user.id", ondelete="SET NULL"),
        nullable=True,
    )

    creator: Mapped["UserModel"] = relationship(uselist=False)
