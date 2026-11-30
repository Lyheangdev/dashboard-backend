from dataclasses import dataclass


@dataclass
class DeleteAnyPermissionsCommand:
    permission_ids: list[int]
