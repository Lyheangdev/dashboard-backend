from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.infrastructure.models.core.timestamp_model import TimestampModel

if TYPE_CHECKING:
    from src.infrastructure.models.user.user_model import UserModel


class LocationModel(TimestampModel):
    __tablename__ = "location"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    location: Mapped[str] = mapped_column(String(150), nullable=True, unique=True)
    remark: Mapped[str] = mapped_column(String(255), nullable=True, default=None)

    creator_id: Mapped[int] = mapped_column(
        ForeignKey("internal_user.id", ondelete="SET NULL"),
        nullable=True,
    )

    creator: Mapped["UserModel"] = relationship(foreign_keys=[creator_id], uselist=False)
