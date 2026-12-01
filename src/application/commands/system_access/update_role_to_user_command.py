from dataclasses import dataclass


@dataclass(frozen=True)
class UpdateRoleToUserCommand:
    user_id: int
    role_id: int
