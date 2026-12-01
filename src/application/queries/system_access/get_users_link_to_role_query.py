from dataclasses import dataclass


@dataclass(frozen=True)
class GetUsersLinkToRoleQuery:
    role_id: int
    page: int
    page_size: int
