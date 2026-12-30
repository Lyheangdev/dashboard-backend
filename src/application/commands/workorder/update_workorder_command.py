from dataclasses import dataclass


@dataclass
class UpdateWorkorderCommand:
    workorder_id: int
    project_id: int | None
    code: str | None
    status: int | None
    qty: int | None
    note: str | None = None
