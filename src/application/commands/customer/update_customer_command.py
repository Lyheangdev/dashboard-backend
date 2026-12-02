from dataclasses import dataclass


@dataclass
class UpdateCustomerCommand:
    customer_id: int
    name: str | None = None
    description: str | None = None
