from dataclasses import dataclass


@dataclass
class DeletePermissionCommand:
    permission_id: int
