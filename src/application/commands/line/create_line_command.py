from dataclasses import dataclass


@dataclass
class CreateLineCommand:
    name: str
    note: str | None = None
