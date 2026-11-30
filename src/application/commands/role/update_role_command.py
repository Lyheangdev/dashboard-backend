from dataclasses import dataclass, field


@dataclass
class UpdateRoleCommand:
    role_id: int
    role: str | None = None
    remark: str | None = None
    menus_ids: list[int] | None = field(default_factory=list)
    permission_ids: list[int] | None = field(default_factory=list)
