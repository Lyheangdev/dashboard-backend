from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ProjectDto(BaseModel):
    id: int
    customer_id: int | None = None
    name: str
    unit_per_hour: int
    note: str | None
    created_at: datetime | None = None
    updated_at: datetime | None = None
    created_by: str | None = None


class CreateProjectDto(BaseModel):
    customer_id: int
    name: str = Field(min_length=1)
    unit_per_hour: int = Field(gt=0)
    note: str | None = Field(default=None, min_length=1)


class UpdateProjectDto(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    customer_id: int | None = Field(default=None, ge=1)
    name: str | None = Field(default=None, min_length=1)
    unit_per_hour: int | None = Field(default=None, gt=0)
    note: str | None = Field(default=None, min_length=1)


class DeleteAnyProjectDto(BaseModel):
    project_ids: list[int] = Field(min=1)
