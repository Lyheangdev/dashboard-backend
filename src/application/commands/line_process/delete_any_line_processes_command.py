from dataclasses import dataclass


@dataclass
class DeleteAnyLineProcessesCommand:
    line_process_ids: list[int]
