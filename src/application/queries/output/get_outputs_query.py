from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class GetOutputsQuery:
    page: int = 1
    page_size: int = 25
    search: str | None = None
    project_id: int | None = None
    process_id: int | None = None
    line_process_id: int | None = None
    publish_date: date | None = None
    shift: int | None = None
    workorder_id: int | None = None
    joborder_id: int | None = None
    output_yield: int | None = None
