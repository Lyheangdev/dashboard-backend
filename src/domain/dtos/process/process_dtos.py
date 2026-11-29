from pydantic import BaseModel, Field


class Process(BaseModel):
    id: int
    process: str
    note: str


class CraeteProcessDto(BaseModel):
    process: str = Field(min_length=3)
    note: str | None = Field(min_length=1)
