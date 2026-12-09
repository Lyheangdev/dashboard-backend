from dataclasses import dataclass


@dataclass(frozen=True)
class CreateJobOrderCommand:
    workorder_id: int
    qty: int
    code: str | None = None
    note: str | None = None
