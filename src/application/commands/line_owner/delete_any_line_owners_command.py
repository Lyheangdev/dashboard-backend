from dataclasses import dataclass


@dataclass
class DeleteAnyLineOwnersCommand:
    line_owner_ids: list[int]
