from dataclasses import dataclass, field


@dataclass
class GetCustomersQuery:
    page: int = field(default=1)
    page_size: int = field(default=25)
