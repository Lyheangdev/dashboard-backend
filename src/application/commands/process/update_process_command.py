from dataclasses import dataclass


@dataclass
class UpdateProcessCommand:
    process_id: int
    process: str | None = None
    note: str | None = None
