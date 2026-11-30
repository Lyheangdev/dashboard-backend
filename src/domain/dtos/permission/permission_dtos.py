from pydantic import BaseModel, ConfigDict, Field


class BasePermissionDto(BaseModel):
    model_config = ConfigDict({"from_attributes": True})
    action: str = Field(min_length=1, max_length=50)
    resource: str = Field(min_length=1, max_length=40)


class PermissionDto(BasePermissionDto):
    id: int | None
    action: str | None = None
    resource: str | None = None


class CreatePermissionDto(BasePermissionDto):
    pass


class DeletePermissionsDto(BaseModel):
    permission_ids: list[int] = Field(min_length=1)
