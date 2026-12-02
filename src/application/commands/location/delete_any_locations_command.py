from dataclasses import dataclass


@dataclass(frozen=True)
class DeleteAnyLocationsCommand:
    location_ids: list[int]
