from pydantic import BaseModel

from src.domain.dtos.defection_info.defection_info_dtos import DefectionInfoDto
from src.domain.dtos.downtime_info.downtime_info_dtos import DowntimeInfoDto
from src.domain.dtos.joborder.joborder_dtos import JobOrderDto
from src.domain.dtos.line_process.line_process_dtos import LineProcessFlatDto
from src.domain.dtos.location.location_dtos import LocationDto
from src.domain.dtos.process.process_dtos import ProcessDto
from src.domain.dtos.project.project_dtos import ProjectDto
from src.domain.dtos.workorder.workorder_dtos import WorkOrderDto


class OutputConfigDto(BaseModel):
    processes: list[ProcessDto] | None
    workorders: list[WorkOrderDto] | None
    projects: list[ProjectDto] | None
    joborders: list[JobOrderDto] | None
    locations: list[LocationDto] | None
    line_processes: list[LineProcessFlatDto] | None
    defection_infos: list[DefectionInfoDto] | None
    downtime_infos: list[DowntimeInfoDto] | None
