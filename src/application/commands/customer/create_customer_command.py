from dataclasses import dataclass


@dataclass
class CreateCustomerCommand:
    name: str
    description: str | None = None
