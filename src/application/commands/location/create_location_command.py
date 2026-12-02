from dataclasses import dataclass


@dataclass(frozen=True)
class CreateLocationCommand:
    location: str
    remark: str | None
