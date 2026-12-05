from dataclasses import dataclass


@dataclass(frozen=True)
class DeleteAnyOutputsCommand:
    output_ids: list[int]
