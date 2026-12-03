from dataclasses import dataclass


@dataclass
class CreateLineProcessCommand:
    process_id: int
    line_id: int
    status: int
    remark: str | None = None
