from dataclasses import dataclass


@dataclass
class DeleteAnyProcessesCommand:
    process_ids: list[int]
