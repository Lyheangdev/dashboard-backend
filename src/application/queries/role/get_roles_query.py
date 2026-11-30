from dataclasses import dataclass


@dataclass
class GetRolesQuery:
    page: int = 1
    page_size: int = 100
