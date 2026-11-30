from dataclasses import dataclass


@dataclass
class UpdateViewCommand:
    view_id: int
    menu: str | None = None
    miscellaneous: str | None = None
    note: str | None = None
