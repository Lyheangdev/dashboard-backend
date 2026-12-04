from pydantic import BaseModel, ConfigDict, Field


class WorkOrderDto(BaseModel):
    id: int
    code: str
    status: int | None
    note: str | None


class CreateWorkOrderDto(BaseModel):
    project_id: int = Field(gt=0)
    code: str = Field(min_length=1)
    status: int = Field(ge=0)
    note: str | None = Field(default=None, min_length=1)


class UpdateWorkOrderDto(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    project_id: int | None = Field(default=None, gt=0)
    code: str | None = Field(default=None, min_length=1)
    status: int | None = Field(default=None, ge=0)
    note: str | None = Field(default=None, min_length=1)


class DeleteAnyWorkOrderDto(BaseModel):
    workorder_ids: list[int] = Field(min_length=1)
