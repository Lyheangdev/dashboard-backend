from redis.asyncio import Redis
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.dependencies.cache_deps import CacheManager
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.dtos.stats.stats_dtos import GeneralStatsTotalDto
from src.domain.utils.cache.cache_key import CacheKey
from src.infrastructure.models.customer.customer_model import CustomerModel
from src.infrastructure.models.joborder.joborder_model import JoborderModel
from src.infrastructure.models.line_owner.line_owner_model import LineOwnerModel
from src.infrastructure.models.line_process.line_process_model import LineProcessModel
from src.infrastructure.models.process.process_model import ProcessModel
from src.infrastructure.models.project.project_model import ProjectModel
from src.infrastructure.models.workorder.workorder_model import WorkorderModel


class StatsService:
    def __init__(self, async_session: AsyncSession, cache_manager: CacheManager, redis: Redis):
        self.async_session = async_session
        self.cache_manager = cache_manager
        self.redis = redis

    async def query_general_stats(self) -> GeneralStatsTotalDto:
        cache_key = CacheKey.get_general_stats_cache_key()
        cached_data = await self.cache_manager.obtain_cache(
            key=cache_key, parse_schema=GeneralStatsTotalDto
        )

        if cached_data is None:
            async with self.async_session.begin():
                stmt = select(
                    select(func.count())
                    .select_from(CustomerModel)
                    .scalar_subquery()
                    .label(name="customers"),
                    select(func.count())
                    .select_from(ProjectModel)
                    .scalar_subquery()
                    .label(name="projects"),
                    select(func.count())
                    .select_from(ProcessModel)
                    .scalar_subquery()
                    .label(name="processes"),
                    select(func.count())
                    .select_from(LineProcessModel)
                    .scalar_subquery()
                    .label(name="lines"),
                    select(func.count())
                    .select_from(LineOwnerModel)
                    .scalar_subquery()
                    .label(name="line_owners"),
                    select(func.count())
                    .select_from(WorkorderModel)
                    .scalar_subquery()
                    .label(name="workorders"),
                    select(func.count())
                    .select_from(JoborderModel)
                    .scalar_subquery()
                    .label(name="joborders"),
                )

                run_script = await self.async_session.execute(stmt)
                counter = run_script.one()
                sql_mapper = dict(counter._mapping)
                cached_data = GeneralStatsTotalDto(
                    total_joborders=sql_mapper.get("joborders", 0),
                    total_line_owners=sql_mapper.get("line_owners", 0),
                    total_lines=sql_mapper.get("lines", 0),
                    total_processes=sql_mapper.get("processes", 0),
                    total_projects=sql_mapper.get("projects", 0),
                    total_workorders=sql_mapper.get("workorders", 0),
                    total_customers=sql_mapper.get("customers", 0),
                )

        await self.cache_manager.save_into_cache(key=cache_key, payload=cached_data)
        return cached_data

    async def get_general_stats_total(self):
        response = await self.query_general_stats()

        return ApiSingletonResponse(
            status="success",
            message="Retrieved total stats successfully.",
            data=response,
        )
