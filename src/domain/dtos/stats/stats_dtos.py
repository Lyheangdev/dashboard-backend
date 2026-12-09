from pydantic import BaseModel


class GeneralStatsTotalDto(BaseModel):
    total_projects: int
    total_lines: int
    total_workorders: int
    total_joborders: int
    total_processes: int
    total_line_owners: int
    total_customers: int
