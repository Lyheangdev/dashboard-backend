from sqlalchemy.ext.asyncio import AsyncSession

from src.application.queries.process.get_processes_query import GetProcessesQuery
from src.domain.dtos.process.process_dtos import Process
from src.domain.dtos.response_dtos import ApiCollectionResponse
from src.infrastructure.repositories.process.process_repository import ProcessRepositoy


class GetProcessesHandler:
    def __init__(self, async_session: AsyncSession, repository: ProcessRepositoy):
        self.async_session = async_session
        self.repository = repository

    async def handle(self, query: GetProcessesQuery):
        async with self.async_session.begin():
            result = await self.repository.find_all_processes()
        return ApiCollectionResponse(
            status="success",
            message="Retrieved all process successfully",
            data=[Process(id=p.id, process=p.process, note=p.note) for p in (result or [])],
            metadata=None,
        )
