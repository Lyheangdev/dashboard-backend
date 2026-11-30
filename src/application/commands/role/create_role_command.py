from dataclasses import dataclass


@dataclass
class CreateRoleCommand:
    role: str
    remark: str | None = None
    menus_ids: list[int] | None = None
    permission_ids: list[int] | None = None
