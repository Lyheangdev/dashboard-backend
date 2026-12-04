from pydantic import BaseModel, ConfigDict, Field


class JobOrderDto(BaseModel):
    id: int
    code: str
    status: int | None
    note: str | None


class CreateJobOrderDto(BaseModel):
    workorder_id: int = Field(gt=0)
    code: str = Field(min_length=1)
    status: int = Field(ge=0)
    note: str | None = Field(default=None, min_length=1)


class UpdateJobOrderDto(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    workorder_id: int | None = Field(default=None, gt=0)
    code: str | None = Field(default=None, min_length=1)
    status: int | None = Field(default=None, ge=0)
    note: str | None = Field(default=None, min_length=1)


class DeleteAnyJobOrderDto(BaseModel):
    joborder_ids: list[int] = Field(min_length=1)
