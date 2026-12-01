from dataclasses import dataclass


@dataclass(frozen=True)
class AddRoleToUserCommand:
    user_id: int
    role_id: int
