from dataclasses import dataclass


@dataclass
class DeleteCustomerCommand:
    customer_id: int
