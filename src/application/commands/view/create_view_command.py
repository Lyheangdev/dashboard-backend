from dataclasses import dataclass, field


@dataclass
class CreateViewCommand:
    menu: str
    miscellaneous: str | None = None
    note: str | None = None
