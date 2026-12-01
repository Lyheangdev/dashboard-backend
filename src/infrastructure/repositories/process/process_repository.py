from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.process.create_process_command import CreateProcessCommand
from src.infrastructure.models.process.process_model import ProcessModel


class ProcessRepositoy:
    def __init__(self, asyn_session: AsyncSession):
        self.session = asyn_session

    # @! Find process by id
    async def find_all_processes(self):
        stmt = select(ProcessModel)
        run_script = await self.session.execute(stmt)
        return run_script.scalars().all()

    # @! Create process
    async def create_process(self, command: CreateProcessCommand):
        process_model = ProcessModel()
        process_model.user_id = command.user_id
        process_model.process = command.process
        process_model.note = command.note
        self.session.add(process_model)
        await self.session.flush()
        await self.session.refresh(process_model)
        return process_model
