from dataclasses import dataclass


@dataclass
class GetPermissionsQuery:
    page: int = 1
    page_size: int = 500
