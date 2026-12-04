from dataclasses import dataclass


@dataclass
class DeleteAnyJobOrdersCommand:
    joborder_ids: list[int]
