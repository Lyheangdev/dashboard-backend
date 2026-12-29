from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.queries.line_owner.get_line_owners_query import GetLineOwnersQuery
from src.domain.dtos.line_owner.line_owner_dtos import LineOwnerDto, OwnerLine
from src.domain.dtos.response_dtos import ApiCollectionResponse
from src.domain.dtos.user.user_dtos import UserDto
from src.domain.entities.user_entity import UserEntity
from src.domain.utils.cache.redis_helper import CacheManager
from src.domain.utils.pagination_helper import calculateOffset, calculatePaginationParmas
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.repositories.line_owner.line_owner_repository import LineOwnerRepository


class GetLineOwnersHandler:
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

    async def handle(self, query: GetLineOwnersQuery):
        async with self.async_session.begin():
            line_owners = await self.line_owner_repo.find_all_with_pagination(
                page_size=query.page_size,
                offset=calculateOffset(
                    page=query.page,
                    page_size=query.page_size,
                ),
            )

        # log
        setActorContext(user_id=self.user.id)

        return ApiCollectionResponse(
            status="success",
            message="Retrieved line owners successfully.",
            data=[
                LineOwnerDto(
                    id=lw.id,
                    remark=lw.remark,
                    owner=UserDto(
                        id=lw.owner.id,
                        first_name=lw.owner.first_name,
                        last_name=lw.owner.last_name,
                        code=lw.owner.code,
                        email=lw.owner.email,
                        asset_identifier=lw.owner.asset_identifier,
                    )
                    if lw.owner is not None
                    else None,
                    created_at=lw.created_at,
                    updated_at=lw.updated_at,
                    created_by=f"{lw.creator.first_name} {lw.creator.last_name}",
                    line=OwnerLine(
                        line_id=lw.line_process.line.id
                        if lw.line_process.line is not None
                        else None,
                        process_id=lw.line_process.id
                        if lw.line_process.process is not None
                        else None,
                        line_name=lw.line_process.line.name
                        if lw.line_process.process is not None
                        else None
                        if lw.line_process.line is not None
                        else None,
                        process_name=lw.line_process.process.process,
                    )
                    if lw.line_process is not None
                    else None,
                )
                for lw in (line_owners)
            ]
            if len(line_owners) > 0
            else [],
            metadata=calculatePaginationParmas(
                page=query.page,
                page_size=query.page_size,
                total=len(line_owners),
            ),
        )
