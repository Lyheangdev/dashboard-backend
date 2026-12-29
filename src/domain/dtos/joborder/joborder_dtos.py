from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from src.domain.dtos.workorder.workorder_dtos import WorkOrderDto


class JobOrderDto(BaseModel):
    id: int
    code: str | None = None
    workorder_id: int | None = None
    qty: int | None = None
    note: str | None = None
    workorder: WorkOrderDto | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None
    created_by: str | None = None


class CreateJobOrderDto(BaseModel):
    workorder_id: int = Field(gt=0)
    code: str | None = None
    qty: int = Field(ge=0)
    note: str | None = None


class UpdateJobOrderDto(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    workorder_id: int | None = None
    code: str | None = None
    qty: int | None = Field(default=None, ge=0)
    note: str | None = None


class DeleteAnyJobOrderDto(BaseModel):
    joborder_ids: list[int] = Field(min_length=1)
