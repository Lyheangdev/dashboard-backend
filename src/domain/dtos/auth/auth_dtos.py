from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class LocalAccessTokenDto(BaseModel):
    access_token: str
    token_type: str = "bearer"


class LoginDto(BaseModel):
    code: str = Field(
        min=1, max=10, description="Employee code for authenticating user into system"
    )
    password: str = Field(
        min_length=8, max_length=20, description="Login password must be at least 8 characters"
    )


class AuthUserDto(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email: str
    full_name: str | None = None
    bio: str | None = None
    profile_url: str | None = None
    role: str | None = None
    isBanned: bool = False
    status: int | None = None
    code: str | None = None
    permissions: list[str] | None = Field(default_factory=list)
    views: list[str] | None = Field(default_factory=list)
    resources: list[str] | None = Field(default_factory=list)
    created_at: datetime | None = None
    updated_at: datetime | None = None
