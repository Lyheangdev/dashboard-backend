from dataclasses import dataclass


@dataclass(frozen=True)
class GetUserLinkToRoleQuery:
    user_id: int
