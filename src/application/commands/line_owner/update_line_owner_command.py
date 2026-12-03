from dataclasses import dataclass


@dataclass
class UpdateLineOwnerCommand:
    line_owner_id: int
    owner_id: int | None = None
    line_process_id: int | None = None
    remark: str | None = None
