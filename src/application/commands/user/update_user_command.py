from dataclasses import dataclass, field


@dataclass(frozen=True)
class UpdateUserCommand:
    user_id: int
    code: str
    first_name: str | None = None
    last_name: str | None = None
    email: str | None = None
    isBanned: bool | None = False
    status: int | None = 0
    bio: str | None = None
