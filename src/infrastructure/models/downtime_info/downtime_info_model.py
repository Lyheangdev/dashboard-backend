from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.infrastructure.models.core.timestamp_model import TimestampModel

if TYPE_CHECKING:
    from src.infrastructure.models.user.user_model import UserModel


class DowntimeInfoModel(TimestampModel):
    __tablename__ = "downtime_info"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(200), nullable=True, default=None, unique=True)
    symptom: Mapped[str] = mapped_column(String(255), nullable=True, default=None, index=True)
    remark: Mapped[str] = mapped_column(String(255), nullable=True, default=None)

    creator_id: Mapped[int] = mapped_column(
        ForeignKey("internal_user.id", ondelete="SET NULL"),
        nullable=True,
    )

    creator: Mapped["UserModel"] = relationship(uselist=False)
