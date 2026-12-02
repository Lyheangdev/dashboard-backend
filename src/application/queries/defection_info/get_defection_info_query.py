from dataclasses import dataclass


@dataclass(frozen=True)
class GetDefectionInfoQuery:
    defection_info_id: int
