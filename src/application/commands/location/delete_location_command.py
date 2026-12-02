from dataclasses import dataclass


@dataclass(frozen=True)
class DeleteLocationCommand:
    location_id: int
