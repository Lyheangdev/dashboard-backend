from dataclasses import dataclass

from src.domain.enums.api_entities.api_user_entity_enum import EUserStatus


@dataclass(frozen=True)
class UpdateUserStatusCommand:
    user_id: int
    user_status: EUserStatus
