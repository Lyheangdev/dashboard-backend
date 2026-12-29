from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class LocationDto(BaseModel):
    id: int
    location: str
    remark: str | None
    created_at: datetime | None = None
    updated_at: datetime | None = None
    created_by: str | None = None


class CreateLocationDto(BaseModel):
    location: str = Field(min_length=1)
    remark: str | None = Field(default=None, min_length=1)


class UpdateLocationDto(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    location: str | None = Field(default=None, min=1)
    remark: str | None = Field(default=None, min=1)


class DeleteAnyLocationDto(BaseModel):
    location_ids: list[int] = Field(min=1)
