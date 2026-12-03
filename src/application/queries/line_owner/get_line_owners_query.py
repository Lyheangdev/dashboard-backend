from dataclasses import dataclass


@dataclass
class GetLineOwnersQuery:
    page: int = 1
    page_size: int = 25
