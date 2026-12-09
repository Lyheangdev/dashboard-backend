from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal


@dataclass
class UpdateOutputCommand:
    output_id: int
    process_id: int | None = None
    wo_id: int | None = None
    jo_id: int | None = None
    project_id: int | None = None
    downtime_info_id: int | None = None
    defection_info_id: int | None = None
    location_id: int | None = None
    line_process_id: int | None = None
    shift: int | None = None
    start_datetime: datetime | None = None
    end_datetime: datetime | None = None
    publish_date: date | None = None
    cycle_time: Decimal | None = None
    operation_ratio: Decimal | None = None
    output_yield: Decimal | None = None
    output_actual: int | None = None
    status: int | None = None
    downtime_minutes: Decimal | None = None
    defect_qty: int | None = None
    remark: str | None = None
