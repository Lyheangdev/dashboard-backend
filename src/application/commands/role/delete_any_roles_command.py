from dataclasses import dataclass, field


@dataclass
class DeleteAnyRolesCommand:
    role_ids: list[int] = field(default_factory=list)
