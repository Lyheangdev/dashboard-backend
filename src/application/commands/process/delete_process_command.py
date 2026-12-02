from dataclasses import dataclass


@dataclass
class DeleteProcessCommand:
    process_id: int
