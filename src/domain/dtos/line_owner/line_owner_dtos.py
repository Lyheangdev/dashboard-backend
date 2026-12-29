from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from src.domain.dtos.user.user_dtos import UserDto


class OwnerLine(BaseModel):
    line_id: int | None
    process_id: int | None
    line_name: str | None
    process_name: str | None


class LineOwnerDto(BaseModel):
    id: int
    owner: UserDto | None
    line: OwnerLine | None
    remark: str | None
    created_at: datetime | None = None
    updated_at: datetime | None = None
    created_by: str | None = None


class CreateLineOwnerDto(BaseModel):
    line_process_id: int = Field(gt=0)
    owner_id: int = Field(gt=0)
    remark: str | None = Field(default=None, min_length=1)


class UpdateLineOwnerDto(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    owner_id: int | None = Field(default=None, gt=1)
    line_process_id: int | None = Field(default=None, gt=0)
    remark: str | None = Field(default=None)


class DeleteAnyLineOwnerDto(BaseModel):
    line_owner_ids: list[int] = Field(min_length=1)
