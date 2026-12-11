from redis.asyncio import Redis

from src.domain.dtos.pub_sub_dtos import SSEEventBroker
from src.domain.enums.pub_sub_key_enum import PubSubKey


async def publish_event(*, redis: Redis, channel: PubSubKey, schema: SSEEventBroker):
    await redis.publish(channel=channel, message=schema.model_dump_json())
