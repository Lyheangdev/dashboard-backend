from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.enums.api_entities.api_auditing_status_entity_enum import EAuditingStatus
from src.domain.enums.authorities_enum import EPermission, EResource
from src.infrastructure.models.auditing.auditing_model import AuditingModel
from src.infrastructure.repositories.auditting.auditting_repository import AudittingRepositoy


class AudittingService:
    def __init__(self, async_session: AsyncSession):
        self.async_session = async_session
        self.auditting_repo = AudittingRepositoy(asyn_session=async_session)

    async def snapshot_auditting(
        self,
        *,
        name: str,
        role: str,
        resource: EResource,
        action: EPermission,
        status: EAuditingStatus | None = None,
    ):
        auditting_model = AuditingModel()
        auditting_model.user = name
        auditting_model.role = role
        auditting_model.resource = resource.value
        auditting_model.action = action.value
        auditting_model.status = status or EAuditingStatus.SUCCESS.value

        await self.auditting_repo.create_auditing(auditting_model)
