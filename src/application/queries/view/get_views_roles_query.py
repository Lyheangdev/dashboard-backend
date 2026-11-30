from dataclasses import dataclass


@dataclass
class GetViewsRolesQuery:
    page: int = 1
    page_size: int = 100
