from datetime import date
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field

from src.domain.dtos.defection_info.defection_info_dtos import DefectionInfoDto
from src.domain.dtos.downtime_info.downtime_info_dtos import DowntimeInfoDto
from src.domain.dtos.joborder.joborder_dtos import JobOrderDto
from src.domain.dtos.line_process.line_process_dtos import LineProcessFlatDto
from src.domain.dtos.location.location_dtos import LocationDto
from src.domain.dtos.output.output_dtos import OutputDto
from src.domain.dtos.process.process_dtos import ProcessDto
from src.domain.dtos.project.project_dtos import ProjectDto
from src.domain.dtos.workorder.workorder_dtos import WorkOrderDto
from src.domain.enums.api_entities.api_shift_entiry_enum import EShift


class OutputConfigDto(BaseModel):
    processes: list[ProcessDto] | None
    workorders: list[WorkOrderDto] | None
    projects: list[ProjectDto] | None
    joborders: list[JobOrderDto] | None
    locations: list[LocationDto] | None
    line_processes: list[LineProcessFlatDto] | None
    defection_infos: list[DefectionInfoDto] | None
    downtime_infos: list[DowntimeInfoDto] | None


class LineProcessesOutputsParams(BaseModel):
    process_id: int = Field(ge=0, description="Process id, ex: 1,2,3 ...")
    today: date = Field(description="Supported format:YYYY-MM-DD, ex: 2026-12-09")
    shift: EShift = Field(default=EShift.DAY_SHIFT, description="1 = Day shift, 2 = Night shift")


class LineProcessesOutputsConfigDto(BaseModel):
    line_processes: list[LineProcessFlatDto] | None
    outputs: list[OutputDto] | None


class ClientContextDto(BaseModel):
    process_id: int | None = None
    line_process_id: int | None = None


class SummaryYieldsDto(BaseModel):
    process_id: int | None = None
    process_name: str | None = None
    shift: int | None = None
    overall_yield: Decimal | None = None


class SummaryYieldTotalDot(BaseModel):
    day: list[SummaryYieldsDto] = Field(default_factory=list)
    night: list[SummaryYieldsDto] = Field(default_factory=list)


class SystemContextDto(BaseModel):
    type: Literal["refresh"] = "refresh"
