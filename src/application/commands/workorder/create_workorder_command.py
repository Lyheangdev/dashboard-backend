from dataclasses import dataclass


@dataclass
class CreateWorkorderCommand:
    project_id: int
    code: str
    status: int
    note: str | None = None
