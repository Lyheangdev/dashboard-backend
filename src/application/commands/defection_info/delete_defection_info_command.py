from dataclasses import dataclass


@dataclass(frozen=True)
class DeleteDefectionInfoCommand:
    defection_info_id: int
