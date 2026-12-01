from dataclasses import dataclass


@dataclass(frozen=True)
class CreateUserCommmand:
    email: str
    code: str
    first_name: str | None = None
    last_name: str | None = None
    password: str | None = None
    bio: str | None = None
