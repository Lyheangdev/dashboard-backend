from dataclasses import dataclass


@dataclass(frozen=True)
class UpdateUserAccessibilityCommand:
    user_id: int
    is_bann: bool = False
