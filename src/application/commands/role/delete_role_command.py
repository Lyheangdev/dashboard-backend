from dataclasses import dataclass


@dataclass
class DeleteRoleCommand:
    role_id: int
