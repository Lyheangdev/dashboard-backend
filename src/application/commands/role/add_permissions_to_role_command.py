from dataclasses import dataclass


@dataclass
class AddPermissionsToRoleCommand:
    role_id: int
    permission_ids: list[int] | None = None
