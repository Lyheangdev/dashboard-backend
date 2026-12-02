from dataclasses import dataclass


@dataclass(frozen=True)
class UpdateDefectionInfoCommand:
    defection_info_id: int
    mode: str | None
    note: str | None
