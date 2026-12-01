from dataclasses import dataclass


@dataclass(frozen=True)
class DeleteAnyUsersCommand:
    user_ids: list[int]
