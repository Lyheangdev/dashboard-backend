from dataclasses import dataclass


@dataclass
class CreateProcessCommand:
    process: str
    note: str | None = None
