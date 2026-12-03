from dataclasses import dataclass


@dataclass
class CreateProjectCommand:
    customer_id: int
    name: str
    unit_per_hour: int
    note: str | None = None
