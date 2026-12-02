from dataclasses import dataclass


@dataclass(frozen=True)
class DeleteAnyDowntimeInfosCommand:
    downtime_info_ids: list[int]
