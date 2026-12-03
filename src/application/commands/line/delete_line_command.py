from dataclasses import dataclass


@dataclass
class DeleteLineCommand:
    line_id: int
