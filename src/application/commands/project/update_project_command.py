from dataclasses import dataclass


@dataclass
class UpdateProjectCommand:
    project_id: int
    customer_id: int | None = None
    name: str | None = None
    unit_per_hour: int | None = None
    note: str | None = None
