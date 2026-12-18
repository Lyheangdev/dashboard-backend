from zoneinfo import ZoneInfo

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

# from apscheduler.triggers.interval import IntervalTrigger
from redis.asyncio import Redis

from src.domain.dtos.config.config_dtos import SystemContextDto
from src.domain.dtos.pub_sub_dtos import SSEEventBroker
from src.domain.enums.pub_sub_key_enum import PubSubKey
from src.domain.utils.publish_helper import publish_event

# Explicitly define Cambodia timezone
CAMBODIA_TZ = ZoneInfo("Asia/Phnom_Penh")
scheduler = AsyncIOScheduler(timezone=CAMBODIA_TZ)


# --- Just temperary
async def refresh_system(redis: Redis):
    await publish_event(
        channel=PubSubKey.SYSTEM_REFRESH,
        redis=redis,
        schema=SSEEventBroker(
            event=PubSubKey.SYSTEM_REFRESH, message=SystemContextDto(type="refresh")
        ),
    )


def start_scheduler(redis: Redis):
    # scheduler.add_job(
    #     refresh_system,
    #     trigger=IntervalTrigger(seconds=15),
    #     id="schedule-run-every-10-seconds",
    #     replace_existing=True,
    #     max_instances=1,
    #     args=[redis],
    # )

    scheduler.add_job(
        refresh_system,
        trigger=CronTrigger(hour="8,20", minute=0, timezone=CAMBODIA_TZ),
        id="schedule-run-twice-daily",
        replace_existing=True,
        max_instances=1,
        args=[redis],
    )
    scheduler.start()


def stop_scheduler():
    if scheduler.running:
        scheduler.shutdown(wait=False)
