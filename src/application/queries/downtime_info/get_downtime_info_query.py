from dataclasses import dataclass


@dataclass(frozen=True)
class GetDowntimeInfoQuery:
    downtime_info_id: int
