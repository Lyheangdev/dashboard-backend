from dataclasses import dataclass


@dataclass
class CreateWorkorderCommand:
    project_id: int
    code: str
    status: int
    qty: int
    note: str | None = None
