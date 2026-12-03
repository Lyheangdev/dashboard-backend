from dataclasses import dataclass


@dataclass
class DeleteLineOwnerCommand:
    line_owner_id: int
