from dataclasses import dataclass


@dataclass
class GetLineOwnerQuery:
    line_owner_id: int
