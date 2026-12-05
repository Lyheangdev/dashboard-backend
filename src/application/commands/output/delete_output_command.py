from dataclasses import dataclass


@dataclass(frozen=True)
class DeleteOutputCommand:
    output_id: int
