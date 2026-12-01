from dataclasses import dataclass

from src.domain.enums.sorting_enum import ESortOrder


@dataclass
class GetUsersQuery:
    page: int
    page_size: int
    sort_by: str | None = None
    search: str | None = None
    isBanned: bool | None = None
    status: int | None = None
    order_by: ESortOrder | None = None
