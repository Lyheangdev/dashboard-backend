from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.process.create_process_command import CreateProcessCommand
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.infrastructure.repositories.process.process_repository import ProcessRepositoy


class CreateProcessHandler:
    def __init__(self, async_session: AsyncSession, repository: ProcessRepositoy):
        self.async_session = async_session
        self.repository = repository

    async def handle(self, command: CreateProcessCommand):
        async with self.async_session.begin():
            await self.repository.create_process(command=command)
            
        return ApiSingletonResponse(
            status="success", message="Create process successfully.", data=None
        )
