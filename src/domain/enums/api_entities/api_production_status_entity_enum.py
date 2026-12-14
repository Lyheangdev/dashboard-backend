from enum import IntEnum


class EProdStatus(IntEnum):
    RUNNING = 1
    CLOSED = 2
    CUT_OFF_MAINTENANCE = 3
    CUT_OFF_DOWNTIME = 4


class ELineStatus(IntEnum):
    RUNNING = 1
    DOWNTIME = 2
    MAINTENANCE = 3
    UPTIME = 4
    STOPPED = 5
