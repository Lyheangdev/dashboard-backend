from dataclasses import dataclass


@dataclass
class DeleteAnyCustomerCommand:
    customer_ids: list[int]
