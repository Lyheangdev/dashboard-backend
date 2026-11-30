from dataclasses import dataclass, field


@dataclass
class AddViewToRoleCommand:
    role_id: int
    view_ids: list[int] = field(default_factory=list)
