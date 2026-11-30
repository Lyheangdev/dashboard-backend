from dataclasses import dataclass


@dataclass
class RemovePermissionsToRoleCommand:
    role_id: int
    permission_ids: list[int] | None = None
