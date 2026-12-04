from dataclasses import dataclass


@dataclass
class DeleteAnyWorkordersCommand:
    workorder_ids: list[int]
