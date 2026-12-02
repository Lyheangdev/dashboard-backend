from dataclasses import dataclass


@dataclass(frozen=True)
class UpdateDowtimeInfoCommand:
    downtime_info_id: int
    code: str | None
    symptom: str | None
    remark: str | None
