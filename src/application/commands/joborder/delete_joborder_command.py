from dataclasses import dataclass


@dataclass
class DeleteJobOrderCommand:
    joborder_id: int
