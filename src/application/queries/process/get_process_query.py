from dataclasses import dataclass


@dataclass
class GetProcessQuery:
    user_id: int
    process_id: int
