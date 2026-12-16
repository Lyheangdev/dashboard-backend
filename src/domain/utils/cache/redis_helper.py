import json
from dataclasses import asdict, is_dataclass
from datetime import date, datetime
from enum import Enum

from fastapi import HTTPException, status
from pydantic import BaseModel, TypeAdapter
from redis.asyncio import Redis


class CacheManager:
    def __init__(self):
        self.redis: Redis | None = None

    def supplyRedis(self, redis: Redis):
        self.redis = redis

    def checkRedisInstance(self):
        if self.redis is None:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Redis instance not provided, please check!",
            )

    @staticmethod
    def json_serializer(obj):
        if isinstance(obj, (date, datetime)):
            return obj.isoformat()

        if isinstance(obj, Enum):
            return obj.value

        if is_dataclass(obj):
            return asdict(obj)

        return str(obj)

    def serialize_payload(self, payload: object) -> str:
        if isinstance(payload, BaseModel):
            return payload.model_dump_json()

        if is_dataclass(payload):
            payload = asdict(payload)

        if isinstance(payload, list):
            payload = [
                item.model_dump(mode="json")
                if isinstance(item, BaseModel)
                else asdict(item)
                if is_dataclass(item)
                else item
                for item in payload
            ]

        return json.dumps(payload, default=self.json_serializer)

    async def save_into_cache(
        self,
        *,
        key: str,
        payload: object,
        expery_time: int = 300,
    ) -> None:
        self.checkRedisInstance()

        object_to_json = self.serialize_payload(payload)

        await self.redis.set(
            name=key,
            value=object_to_json,
            ex=expery_time,
        )

    async def obtain_cache[T](
        self,
        *,
        key: str,
        parse_schema: type[T],
    ) -> T | None:
        self.checkRedisInstance()

        payload = await self.redis.get(name=key)

        if payload is None:
            return None

        return TypeAdapter(parse_schema).validate_json(payload)

    async def wipe_out_cache(self, *, key: str) -> None:
        self.checkRedisInstance()
        await self.redis.delete(key)

    async def obtain_cache_keys_by_patten(self, *, pattern: str | None = None) -> list[str]:
        self.checkRedisInstance()

        built_pattern = (
            self.redis.scan_iter() if pattern is None else self.redis.scan_iter(match=pattern)
        )

        return [key async for key in built_pattern]

    async def wipe_out_keys_by_pattern(self, *, pattern: str | None = None):
        self.checkRedisInstance()

        if pattern is None:
            return

        keys = [key async for key in self.redis.scan_iter(match=pattern)]

        if keys:
            await self.redis.delete(*keys)
