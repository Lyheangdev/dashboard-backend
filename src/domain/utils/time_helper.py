from datetime import datetime, timezone
from zoneinfo import ZoneInfo


def getCurrentTime() -> str:
    now = datetime.now(ZoneInfo("Asia/Phnom_Penh"))
    return now.strftime("%Y-%m-%d %H:%M:%S")


CAMBODIA_TZ = ZoneInfo("Asia/Phnom_Penh")


def to_utc(dt: datetime):
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=CAMBODIA_TZ)

    return dt.astimezone(timezone.utc)
