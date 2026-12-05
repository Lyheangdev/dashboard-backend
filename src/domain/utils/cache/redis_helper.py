import json
from dataclasses import asdict, is_dataclass
from datetime import date, datetime
from enum import Enum

from fastapi import HTTPException, status
from pydantic import BaseModel
from redis.asyncio import Redis


class CacheManager:
    def __init__(self):
        self.redis = None

    def supplyRedis(self, redis: Redis):
        self.redis = redis

    def checkRedisInstance(self):
        if self.redis is None:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Not provide redis instance, please check!",
            )

    def serialize_payload(self, payload: BaseModel | object) -> str:
        if isinstance(payload, BaseModel):
            return payload.model_dump_json()

        if is_dataclass(payload):
            return json.dumps(
                asdict(payload),
                default=lambda obj: (
                    obj.isoformat()
                    if isinstance(obj, (date, datetime))
                    else obj.value
                    if isinstance(obj, Enum)
                    else str(obj)
                ),
            )
        raise TypeError(f"Unsupported payload type: {type(payload).__name__}")

    async def save_into_cache(
        self, *, key: str, payload: BaseModel, expery_time: int = 300
    ) -> None:
        self.checkRedisInstance()
        object_to_json = self.serialize_payload(payload=payload)
        await self.redis.set(name=key, value=object_to_json, ex=expery_time)

    async def wipe_out_cache(self, *, key: str) -> None:
        self.checkRedisInstance()
        await self.redis.delete(key)

    async def obtain_cache[T](self, *, key: str, parse_schema: type[T]) -> T | None:
        self.checkRedisInstance()
        payload = await self.redis.get(name=key)
        if payload is None:
            return None

        if issubclass(parse_schema, BaseModel):
            return parse_schema.model_validate_json(payload)

        if is_dataclass(parse_schema):
            return parse_schema(**json.loads(payload))

        return TypeError(f"Unsupported schema: {parse_schema}")

    async def obtain_cache_keys_by_patten(self, *, pattern: str | None = None) -> list[str]:
        self.checkRedisInstance()
        built_pattern = (
            self.redis.scan_iter() if pattern is None else self.redis.scan_iter(match=pattern)
        )
        return [key async for key in built_pattern]

    async def wipe_out_keys_by_pattern(self, *, pattern: str | None = None):
        self.checkRedisInstance()
        keys: list[str] = []
        if pattern is None:
            return
        async for key in self.redis.scan_iter(match=f"{pattern}"):
            if isinstance(key, str):
                keys.append(key)
        if len(keys) == 0:
            return
        await self.redis.delete(*keys)


