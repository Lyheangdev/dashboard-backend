from dataclasses import dataclass


@dataclass(frozen=True)
class UnlinkRoleFromUserCommand:
    user_id: int
