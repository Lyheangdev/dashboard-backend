from datetime import date, datetime, time, timezone
from zoneinfo import ZoneInfo

from src.domain.enums.api_entities.api_shift_entiry_enum import EShift


def getCurrentTime() -> str:
    now = datetime.now(ZoneInfo("Asia/Phnom_Penh"))
    return now.strftime("%Y-%m-%d %H:%M:%S")


CAMBODIA_TZ = ZoneInfo("Asia/Phnom_Penh")


def to_utc(dt: datetime):
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=CAMBODIA_TZ)

    return dt.astimezone(timezone.utc)


def get_system_determine_today():
    return date.today()


def get_system_determine_shift():
    current_time = datetime.now(ZoneInfo("Asia/Phnom_Penh")).time()

    if time(8, 0) <= current_time < time(20, 0):
        return EShift.DAY_SHIFT
    else:
        return EShift.NIGHT_SHIFT
