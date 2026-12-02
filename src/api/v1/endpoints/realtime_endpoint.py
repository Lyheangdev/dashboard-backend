from datetime import datetime

from fastapi import APIRouter, Request
from fastapi.responses import StreamingResponse

from src.api.dependencies.cache_deps import RedisClientDeps
from src.domain.enums.endpoint_tag_enum import EApiTag
from src.domain.utils.generators.sse_generator_helper import sseGenerator
from src.infrastructure.logging.config import get_logger

logger = get_logger("Role Resource")
router = APIRouter(prefix="/sse", tags=[EApiTag.ROLE])


#! SEVER SEND EVENT (SSE) REGISTRATIONs
@router.get(
    "/stream",
    tags=[EApiTag.SSE],
    name="Realtime endpoint",
)
async def streamSSE(request: Request, redis_client: RedisClientDeps):

    print("-------------   | SSE CONNECTION STUB | ----------------")
    print()
    print(f"| Established at: {datetime.now()}")
    print(f"| Connection Stub : {request.url}")
    print()
    print("--------------------------------------------------------")

    return StreamingResponse(
        sseGenerator(request=request, redis_client=redis_client),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
