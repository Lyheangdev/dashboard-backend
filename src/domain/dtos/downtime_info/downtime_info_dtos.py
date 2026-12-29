from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class DowntimeInfoDto(BaseModel):
    id: int
    code: str
    symptom: str
    remark: str | None = Field(default=None)
    created_at: datetime | None = None
    updated_at: datetime | None = None
    created_by: str | None = None


class CreateDowntimeInfoDto(BaseModel):
    code: str = Field(min_length=1)
    symptom: str = Field(min_length=1)
    remark: str | None = Field(default=None, min_length=1)


class UpdateDowntimeInfoDto(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    code: str | None = Field(default=None, min_length=1)
    symptom: str | None = Field(default=None, min_length=1)
    remark: str | None = Field(default=None, min_length=1)


class DeleteAnyDowntimeInfoDto(BaseModel):
    downtime_info_ids: list[int] = Field(min_length=1)
