from pydantic import BaseModel, Field


class ViewDto(BaseModel):
    id: int
    menu: str
    miscellaneous: str | None = None
    note: str | None = None


class CreateViewDto(BaseModel):
    menu: str = Field(min_length=2, max_length=50)
    miscellaneous: str | None = Field(default=None, min_length=2)
    note: str | None = Field(default=None, min_length=1)


class UpdateViewDto(BaseModel):
    menu: str | None = Field(default=None, min_length=2, max_length=50, description="menu name")
    miscellaneous: str | None = Field(default=None, min_length=2)
    note: str | None = Field(default=None, min_length=1)


class AddOrRemoveRoleViewDto(BaseModel):
    role_id: int
    view_ids: list[int] = Field(min_length=1)


class RoleViewDto(BaseModel):
    role_id: int
    role: str
    views: list[ViewDto] = Field(default_factory=list)
