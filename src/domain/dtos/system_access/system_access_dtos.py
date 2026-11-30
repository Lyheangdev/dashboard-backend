from pydantic import BaseModel, Field

from src.domain.dtos.response_dtos import BasePagination


class SystemAccessQueryParamsDto(BasePagination):
    role_id: int | None = Field(default=None)


class SystemAccessUserRoleDto(BaseModel):
    user_id: int = Field(min=1)
    role_id: int = Field(min=1)
