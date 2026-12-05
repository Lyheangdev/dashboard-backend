from dataclasses import dataclass


@dataclass(frozen=True)
class GetOutputQuery:
    output_id: int
