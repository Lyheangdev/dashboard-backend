from dataclasses import dataclass


@dataclass(frozen=True)
class DeleteUserCommand:
    user_id: int
