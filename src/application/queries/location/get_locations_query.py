from dataclasses import dataclass


@dataclass(frozen=True)
class GetLocationsQuery:
    page: int = 1
    page_size: int = 25
