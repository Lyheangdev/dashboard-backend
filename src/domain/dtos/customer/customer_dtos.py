from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class CustomerDto(BaseModel):
    id: int
    name: str
    description: str | None
    created_at: datetime | None = None
    updated_at: datetime | None = None
    created_by: str | None = None


class CreateCustomerDto(BaseModel):
    name: str = Field(min_length=1)
    description: str | None = Field(default=None, min_length=1)


class UpdateCustomerDto(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    name: str | None = Field(default=None, min=1)
    description: str | None = Field(default=None, min=1)


class DeleteAnyCustomerDto(BaseModel):
    customer_ids: list[int] = Field(min=1)
