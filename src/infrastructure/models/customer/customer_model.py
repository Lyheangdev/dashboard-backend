from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.infrastructure.models.core.timestamp_model import TimestampModel

if TYPE_CHECKING:
    from src.infrastructure.models.project.project_model import ProjectModel
    from src.infrastructure.models.user.user_model import UserModel


class CustomerModel(TimestampModel):
    __tablename__ = "customer"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(125), unique=True)
    description: Mapped[str] = mapped_column(String(255), nullable=True, default=None)

    creator_id: Mapped[int] = mapped_column(
        ForeignKey("internal_user.id", ondelete="SET NULL"),
        nullable=True,
    )
    
    projects: Mapped[list["ProjectModel"]] = relationship(
        back_populates="customer", passive_deletes=True
    )
    creator: Mapped["UserModel"] = relationship(uselist=False)
