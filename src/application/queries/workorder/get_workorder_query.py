from dataclasses import dataclass


@dataclass
class GetWorkorderQuery:
    workorder_id: int
