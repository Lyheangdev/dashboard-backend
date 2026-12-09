from dataclasses import dataclass


@dataclass
class UpdateJobOrderCommand:
    joborder_id: int
    workorder_id: int | None = None
    code: str | None = None
    qty: int | None = None
    note: str | None = None
