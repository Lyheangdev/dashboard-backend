from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.queries.line_owner.get_line_owner_query import GetLineOwnerQuery
from src.domain.dtos.line_owner.line_owner_dtos import LineOwnerDto, OwnerLine
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.dtos.user.user_dtos import UserDto
from src.domain.entities.user_entity import UserEntity
from src.domain.utils.cache.redis_helper import CacheManager
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.repositories.line_owner.line_owner_repository import LineOwnerRepository


class GetLineOwnerHandler:
    def __init__(
        self,
        async_session: AsyncSession,
        cache_manager: CacheManager,
        redis: Redis,
        user: UserEntity,
        line_owner_repo: LineOwnerRepository,
    ):
        self.async_session = async_session
        self.user = user
        self.redis = redis
        self.cache_manager = cache_manager
        self.line_owner_repo = line_owner_repo

    async def handle(self, query: GetLineOwnerQuery):
        async with self.async_session.begin():
            line_owner = await self.line_owner_repo.find_one_by_id(
                line_owner_id=query.line_owner_id
            )

        # log
        setActorContext(user_id=self.user.id)

        return ApiSingletonResponse(
            status="success",
            message="Retrieved line owner successfully.",
            data=LineOwnerDto(
                id=line_owner.id,
                remark=line_owner.remark,
                owner=UserDto(
                    id=line_owner.owner.id,
                    first_name=line_owner.owner.first_name,
                    last_name=line_owner.owner.last_name,
                    code=line_owner.owner.code,
                    email=line_owner.owner.email,
                    asset_identifier=line_owner.owner.asset_identifier,
                )
                if line_owner.owner is not None
                else None,
                created_at=line_owner.created_at,
                updated_at=line_owner.updated_at,
                created_by=f"{line_owner.creator.first_name} {line_owner.creator.last_name}",
                line=OwnerLine(
                    process_id=line_owner.line_process.process.id
                    if line_owner.line_process.process is not None
                    else None,
                    line_id=line_owner.line_process.id
                    if line_owner.line_process.line is not None
                    else None,
                    line_name=line_owner.line_process.line.name
                    if line_owner.line_process.process is not None
                    else None,
                    process_name=line_owner.line_process.process.process
                    if line_owner.line_process.line is not None
                    else None,
                )
                if line_owner.line_process is not None
                else None,
            )
            if line_owner is not None
            else None,
        )
