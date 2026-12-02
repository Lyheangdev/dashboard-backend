from dataclasses import dataclass


@dataclass(frozen=True)
class UpdateLocationCommand:
    location_id: int
    location: str | None
    remark: str | None
