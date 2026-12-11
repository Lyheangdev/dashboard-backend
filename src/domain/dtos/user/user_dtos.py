from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from src.domain.dtos.response_dtos import Pagination
from src.domain.dtos.role.role_dtos import RoleDto
from src.domain.dtos.view.view_dtos import ViewDto

UserSortByField = Literal["email", "created_at"]


class UserPaginationDto(Pagination):
    sort_by: UserSortByField | None = None
    search: str | None = Field(default=None, description="Search by email or code")
    isBanned: bool | None = None
    status: int | None = None


class BaseUserDto(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    first_name: str | None = None
    last_name: str | None = None
    email: str | None = None
    bio: str | None = None
    code: str | None = None


class UserDto(BaseUserDto):
    model_config = ConfigDict(from_attributes=True)
    id: int | None
    role: RoleDto | None = None
    views: list[ViewDto] = Field(default_factory=list)
    asset_identifier: str | None = None
    status: int | None = None
    isBanned: bool = False
    created_at: datetime | None = None
    updated_at: datetime | None = None
    created_by: str | None = None


class CreateUserDto(BaseModel):
    first_name: str = Field(min_length=1, max_length=20)
    last_name: str = Field(min_length=1, max_length=20)
    email: EmailStr
    code: str = Field(min_length=6, max_length=10)
    password: str | None = Field(min_length=8, max_length=20)
    bio: str | None = Field(default=None, max_length=255)


class UpdateUserDto(BaseModel):
    first_name: str | None = Field(default=None, max_length=20)
    last_name: str | None = Field(default=None, max_length=20)
    email: EmailStr | None = Field(default=None)
    code: str = Field(min_length=6, max_length=10)
    isBanned: bool | None = Field(default=False)
    status: int | None = Field(default=0)
    bio: str | None = Field(default=None, max_length=255)


class DeleteUserDto(BaseModel):
    user_ids: list[int] = Field(min_length=1)
