from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from src.domain.dtos.joborder.joborder_dtos import JobOrderDto
from src.domain.dtos.line_process.line_process_dtos import LineProcessFlatDto
from src.domain.dtos.process.process_dtos import ProcessDto
from src.domain.dtos.project.project_dtos import ProjectDto
from src.domain.dtos.response_dtos import BasePagination
from src.domain.dtos.workorder.workorder_dtos import WorkOrderDto
from src.domain.enums.api_entities.api_shift_entiry_enum import EShift


class OutputPagination(BasePagination):
    search: str | None = Field(default=None, description="Search by workorder or joborder")
    project_id: int | None = Field(default=None, ge=1)
    process_id: int | None = Field(default=None, ge=1)
    line_process_id: int | None = Field(default=None, ge=1)
    publish_date: date | None = Field(default=None)
    shift: EShift | None = Field(default=None)
    workorder_id: int | None = Field(default=None)
    joborder_id: int | None = Field(default=None)
    output_yield: int | None = Field(default=None)
    status: int | None = None


class OutputDto(BaseModel):
    id: int
    process: ProcessDto | None = None
    workorder: WorkOrderDto | None = None
    joborder: JobOrderDto | None = None
    project: ProjectDto | None = None
    downtime_info_id: int | None = None
    defection_info_id: int | None = None
    location_id: int | None = None
    line_process: LineProcessFlatDto | None = None
    shift: int | None = None
    cycle_time: Decimal | None = None
    operation_ratio: Decimal | None = None
    output_yield: Decimal | None = None
    output_actual: Decimal | None = None
    downtime_minutes: Decimal | None = None
    defect_qty: int | None = None
    publish_date: date | None = None
    remark: str | None = None
    status: int | None = None
    start_datetime: datetime | None = None
    end_datetime: datetime | None = None
    created_at: datetime | None = None


class CreateOutputDto(BaseModel):
    process_id: int = Field(ge=1)
    wo_id: int = Field(ge=1)
    jo_id: int = Field(ge=1)
    project_id: int = Field(ge=1)
    downtime_info_id: int | None = Field(default=None, ge=1)
    defection_info_id: int | None = Field(default=None, ge=1)
    location_id: int = Field(ge=1)
    line_process_id: int = Field(ge=1)
    shift: int = Field(ge=0)
    start_datetime: datetime
    end_datetime: datetime
    publish_date: date
    cycle_time: Decimal
    operation_ratio: Decimal
    output_yield: Decimal
    output_actual: int
    status: int
    downtime_minutes: Decimal | None = Field(default=None)
    defect_qty: int | None = Field(default=None)
    remark: str | None = Field(default=None, min_length=1)

    @field_validator("start_datetime", "end_datetime", mode="before")
    @classmethod
    def parse_datetime(cls, value):
        if isinstance(value, str):
            try:
                return datetime.strptime(value, "%Y-%m-%d %H:%M:%S")
            except ValueError:
                raise ValueError("Invalid datetime format. Expected YYYY-MM-DD HH:MM:SS")

        return value


class UpdateOutputDto(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    process_id: int | None = Field(default=None, ge=1)
    wo_id: int | None = Field(default=None, ge=1)
    jo_id: int | None = Field(default=None, ge=1)
    project_id: int | None = Field(default=None, ge=1)
    downtime_info_id: int | None = Field(default=None, ge=1)
    defection_info_id: int | None = Field(default=None, ge=1)
    location_id: int | None = Field(default=None, ge=1)
    line_process_id: int | None = Field(default=None, ge=1)
    shift: int | None = Field(default=None, ge=0)
    start_datetime: datetime | None = Field(default=None)
    end_datetime: datetime | None = Field(default=None)
    publish_date: date | None = Field(default=None)
    cycle_time: Decimal | None = Field(default=None)
    operation_ratio: Decimal | None = Field(default=None)
    output_yield: Decimal | None = Field(default=None)
    output_actual: int | None = Field(default=None)
    downtime_minutes: Decimal | None = Field(default=None)
    defect_qty: int | None = Field(default=None)
    status: int | None = None
    remark: str | None = Field(default=None, min_length=1)

    @field_validator("start_datetime", "end_datetime", mode="before")
    @classmethod
    def parse_datetime(cls, value):
        if isinstance(value, str):
            try:
                return datetime.strptime(value, "%Y-%m-%d %H:%M:%S")
            except ValueError:
                raise ValueError("Invalid datetime format. Expected YYYY-MM-DD HH:MM:SS")

        return value


class DeleteAnyOutputDto(BaseModel):
    output_ids: list[int] = Field(min_length=1)
