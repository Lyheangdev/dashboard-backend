from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from src.domain.dtos.line.line_dtos import LineDto
from src.domain.dtos.process.process_dtos import ProcessDto


class LineProcessFlatDto(BaseModel):
    # line_id == line_process_id in this case
    line_id: int | None = None
    line_name: str | None = None
    line_status: int | None = None
    process_id: int | None = None
    process_name: str | None = None


class LineProcessDto(BaseModel):
    id: int
    status: int
    process: ProcessDto | None = None
    line: LineDto | None = None
    remark: str | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None
    created_by: str | None = None


class CreateLineProcessDto(BaseModel):
    process_id: int = Field(gt=0)
    line_id: int = Field(gt=0)
    status: int = Field(ge=0)
    remark: str | None = None


class UpdateLineProcessDto(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    process_id: int | None = Field(default=None, ge=1)
    line_id: int | None = Field(default=None, ge=1)
    status: int | None = Field(default=None, ge=0)
    remark: str | None = Field(default=None)


class DeleteAnyLineProcessDto(BaseModel):
    line_process_ids: list[int] = Field(min_length=1)
