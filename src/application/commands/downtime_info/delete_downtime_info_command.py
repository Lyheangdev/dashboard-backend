from dataclasses import dataclass


@dataclass(frozen=True)
class DeleteDowntimeInfoCommand:
    downtime_info_id: int
