from dataclasses import dataclass


@dataclass(frozen=True)
class DeleteAnyDefectionInfosCommand:
    defection_info_ids: list[int]
