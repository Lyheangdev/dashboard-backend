from dataclasses import dataclass


@dataclass
class UpdateLineProcessCommand:
    line_process_id: int
    process_id: int | None = None
    line_id: int | None = None
    status: int | None = None
    remark: str | None = None
