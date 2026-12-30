from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class WorkOrderDto(BaseModel):
    id: int
    code: str | None = None
    project_id: int | None = None
    status: int | None = None
    qty: int | None = None
    note: str | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None
    created_by: str | None = None


class CreateWorkOrderDto(BaseModel):
    project_id: int = Field(gt=0)
    code: str = Field(min_length=1)
    status: int = Field(ge=0)
    qty: int = Field(gt=0)
    note: str | None = None


class UpdateWorkOrderDto(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    project_id: int | None = None
    code: str | None = None
    note: str | None = None
    status: int | None = None
    qty: int | None = None


class DeleteAnyWorkOrderDto(BaseModel):
    workorder_ids: list[int] = Field(min_length=1)
