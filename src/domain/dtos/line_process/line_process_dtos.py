from pydantic import BaseModel, ConfigDict, Field

from src.domain.dtos.line.line_dtos import LineDto
from src.domain.dtos.process.process_dtos import ProcessDto


class LineProcessFlatDto(BaseModel):
    # line_id == line_process_id in this case
    line_id: int | None
    line_name: str | None
    line_status: int | None
    process_id: int | None
    process_name: str | None


class LineProcessDto(BaseModel):
    id: int
    process: ProcessDto | None
    line: LineDto | None
    status: int
    remark: str | None


class CreateLineProcessDto(BaseModel):
    process_id: int = Field(gt=0)
    line_id: int = Field(gt=0)
    status: int = Field(ge=0)
    remark: str | None = Field(default=None, min_length=1)


class UpdateLineProcessDto(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    process_id: int | None = Field(default=None, gt=1)
    line_id: int | None = Field(default=None, gt=1)
    status: int | None = Field(default=None, ge=1)
    remark: str | None = Field(default=None)


class DeleteAnyLineProcessDto(BaseModel):
    line_process_ids: list[int] = Field(min_length=1)
