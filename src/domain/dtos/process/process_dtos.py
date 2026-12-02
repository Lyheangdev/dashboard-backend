from pydantic import BaseModel, ConfigDict, Field


class ProcessDto(BaseModel):
    id: int
    process: str
    note: str | None


class CreateProcessDto(BaseModel):
    process: str = Field(min_length=1)
    note: str | None = Field(default=None, min_length=1)


class UpdateProcessDto(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    process: str | None = Field(default=None, min=1)
    note: str | None = Field(default=None, min=1)


class DeleteAnyProcessesDto(BaseModel):
    process_ids: list[int] = Field(min=1)
