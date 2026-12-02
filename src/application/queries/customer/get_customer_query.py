from dataclasses import dataclass


@dataclass
class GetCustomerQuery:
    customer_id: int
