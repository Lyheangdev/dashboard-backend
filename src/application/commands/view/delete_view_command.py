from dataclasses import dataclass


@dataclass
class DeleteViewCommand:
    view_id: int
