from dataclasses import dataclass


@dataclass
class UpdateLineCommand:
    line_id: int
    name: str | None = None
    note: str | None = None
