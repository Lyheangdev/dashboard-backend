from dataclasses import dataclass


@dataclass
class DeleteAnyLinesCommand:
    line_ids: list[int]
