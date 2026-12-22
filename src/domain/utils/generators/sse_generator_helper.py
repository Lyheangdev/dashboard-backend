import asyncio
import time

from fastapi import Request
from redis.asyncio import Redis

from src.domain.enums.pub_sub_key_enum import BasePubSubWildcardKey
from src.infrastructure.config.settings import settings

WILDCARD_SUBSCRIBE_KEYS = [
    BasePubSubWildcardKey.USER,
    BasePubSubWildcardKey.LINE,
    BasePubSubWildcardKey.STATS,
    BasePubSubWildcardKey.OUTPUTS,
    BasePubSubWildcardKey.SUMMARY,
    BasePubSubWildcardKey.SYSTEM,
    BasePubSubWildcardKey.CONFIG,
]


async def sseGenerator(*, request: Request, redis_client: Redis):
    pubsub = redis_client.pubsub()

    client = request.client
    host = client.host if client else "unknown"
    port = client.port if client else "unknown"
    agent = request.headers.get("user-agent", "unknown")

    try:
        # subscribe to specified channels
        if len(WILDCARD_SUBSCRIBE_KEYS) > 0:
            await pubsub.psubscribe(*WILDCARD_SUBSCRIBE_KEYS)

        print(f"[SSE connected: {agent} - {host}:{port}]")

        last_ping = time.monotonic()

        while True:
            # Check request connection
            if await request.is_disconnected():
                break

            message = await pubsub.get_message(ignore_subscribe_messages=True, timeout=1.0)

            if message is not None:
                data = message["data"]

                if isinstance(data, bytes):
                    data = data.decode("utf-8")

                channel = message.get("channel")

                if isinstance(channel, bytes):
                    channel = channel.decode("utf-8")

                # print(f"[REDIS EVENT] Channel: {channel}")

                # Ensure valid SSE formatting
                yield f"data: {data}\n\n"

                last_ping = time.monotonic()

            elif time.monotonic() - last_ping >= (settings.SSE_PING_INTERVAL or 30):
                yield ": ping\n\n"
                last_ping = time.monotonic()

    except asyncio.CancelledError:
        raise

    finally:
        print(f"[SSE disconnected: {agent} - {host}:{port}]")
        try:
            if len(WILDCARD_SUBSCRIBE_KEYS):
                await pubsub.punsubscribe(*WILDCARD_SUBSCRIBE_KEYS)
        finally:
            await pubsub.aclose()
