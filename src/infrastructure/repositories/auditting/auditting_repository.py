from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.infrastructure.models.auditing.auditing_model import AuditingModel


class AudittingRepositoy:
    def __init__(self, asyn_session: AsyncSession):
        self.session = asyn_session

    async def create_auditing(self, model: AuditingModel):
        self.session.add(model)
        await self.session.flush()
        await self.session.refresh(model)
        return model
