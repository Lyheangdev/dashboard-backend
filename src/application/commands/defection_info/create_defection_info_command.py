from dataclasses import dataclass


@dataclass(frozen=True)
class CreateDefectionInfoCommand:
    mode: str
    note: str | None
