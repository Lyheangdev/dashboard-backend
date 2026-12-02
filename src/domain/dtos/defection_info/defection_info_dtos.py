from pydantic import BaseModel, ConfigDict, Field


class DefectionInfoDto(BaseModel):
    id: int
    mode: str
    note: str | None


class CreateDefectionInfoDto(BaseModel):
    mode: str = Field(min_length=1)
    note: str | None = Field(default=None, min_length=1)


class UpdateDefectionInfoDto(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    mode: str | None = Field(default=None, min_length=1)
    note: str | None = Field(default=None, min_length=1)


class DeleteAnyDefectionInfoDto(BaseModel):
    defection_info_ids: list[int] = Field(min_length=1)
