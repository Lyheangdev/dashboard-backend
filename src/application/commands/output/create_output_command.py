from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal


@dataclass
class CreateOutputCommand:
    process_id: int
    wo_id: int
    jo_id: int
    project_id: int
    location_id: int
    line_process_id: int
    shift: int
    start_datetime: datetime
    end_datetime: datetime
    publish_date: date
    cycle_time: Decimal
    operation_ratio: Decimal
    output_yield: Decimal
    output_actual: int
    status: int
    downtime_info_id: int | None = None
    defection_info_id: int | None = None
    downtime_minutes: Decimal | None = None
    defect_qty: int | None = None
    remark: str | None = None
