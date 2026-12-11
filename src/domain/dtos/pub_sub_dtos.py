from datetime import datetime, timezone
from typing import Generic, TypeVar

from pydantic import BaseModel, Field

from src.domain.enums.pub_sub_key_enum import PubSubKey

TMessage = TypeVar("TMessage")
TOptional = TypeVar("TOptional")


class SSEEventBroker(BaseModel, Generic[TMessage, TOptional]):
    event: PubSubKey
    message: TMessage
    optional: TOptional | None = None
    published_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
