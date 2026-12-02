from dataclasses import dataclass


@dataclass(frozen=True)
class GetLocationQuery:
    location_id: int
