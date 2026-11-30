from dataclasses import dataclass


@dataclass
class CreatePermissionCommand:
    resource: str
    action: str
