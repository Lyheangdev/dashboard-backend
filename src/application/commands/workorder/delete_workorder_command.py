from dataclasses import dataclass


@dataclass
class DeleteWorkorderCommand:
    workorder_id: int
