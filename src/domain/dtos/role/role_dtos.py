from typing import List, Optional

from pydantic import BaseModel, Field

from src.domain.dtos.permission.permission_dtos import PermissionDto
from src.domain.dtos.view.view_dtos import ViewDto


class BaseRoleDto(BaseModel):
    role: str = Field(min_length=1, max_length=30)


class RoleDto(BaseRoleDto):
    id: int | None
    role: str | None = None
    remark: str | None = None
    views: Optional[List[ViewDto]] = Field(default_factory=list)
    permissions: Optional[List[PermissionDto]] = Field(default_factory=list)


class CreateRoleDto(BaseRoleDto):
    remark: str | None = Field(default=None, max_length=255)
    menus_ids: List[int] | None = Field(default=None)
    permission_ids: List[int] | None = Field(default=None)


class UpdateRoleDto(BaseModel):
    role: str | None = Field(default=None, max_length=30)
    remark: str | None = Field(default=None, max_length=255)
    view_ids: Optional[List[int]] = Field(default_factory=list)
    permission_ids: Optional[List[int]] = Field(default_factory=list)


class DeleteRolesDto(BaseModel):
    role_ids: list[int] = Field(default_factory=list, min_length=1)


class RolePermissionsDot(BaseModel):
    permission_ids: List[int] = Field(min_length=1)


class RoleUserDto(BaseModel):
    id: int
    first_name: str | None
    last_name: str | None
    code: str | None
    email: str


class ConfigUsersRolesDto(BaseModel):
    users: list[RoleUserDto] = Field(default_factory=list)
    roles: list[RoleDto] = Field(default_factory=list)
