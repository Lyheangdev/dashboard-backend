from dataclasses import dataclass


@dataclass(frozen=True)
class CreatDowtimeInfoCommand:
    code: str
    symptom: str
    remark: str | None = None
