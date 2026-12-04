from dataclasses import dataclass


@dataclass(frozen=True)
class CreateJobOrderCommand:
    workorder_id: int
    code: str
    status: int
    note: str | None = None
