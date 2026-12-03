from dataclasses import dataclass


@dataclass
class CreateLineOwnerCommand:
    line_process_id: int
    owner_id: int
    remark: str | None = None
