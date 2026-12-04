from dataclasses import dataclass


@dataclass
class GetWorkordersQuery:
    page: int = 1
    page_size: int = 25
