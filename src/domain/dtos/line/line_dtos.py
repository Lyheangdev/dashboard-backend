from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class LineDto(BaseModel):
    id: int
    name: str
    note: str | None
    created_at: datetime | None = None
    updated_at: datetime | None = None
    created_by: str | None = None


class CreateLineDto(BaseModel):
    name: str = Field(min_length=1)
    note: str | None = Field(default=None, min_length=1)


class UpdateLineDto(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    name: str | None = Field(default=None, min_length=1)
    note: str | None = Field(default=None, min_length=1)


class DeleteAnyLineDto(BaseModel):
    line_ids: list[int] = Field(min_length=1)
