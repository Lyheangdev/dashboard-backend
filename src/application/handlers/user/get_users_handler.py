from sqlalchemy.ext.asyncio import AsyncSession

from src.application.queries.user.get_users_query import GetUsersQuery
from src.domain.dtos.response_dtos import ApiCollectionResponse
from src.domain.dtos.role.role_dtos import RoleDto
from src.domain.dtos.user.user_dtos import UserDto
from src.domain.entities.user_entity import UserEntity
from src.domain.utils.pagination_helper import calculateOffset, calculatePaginationParmas
from src.infrastructure.logging.log_context import setActorContext
from src.infrastructure.repositories.user.user_repository import UserRepositoy


class GetUsersHandler:
    def __init__(self, async_session: AsyncSession, user: UserEntity, user_repo: UserRepositoy):
        self.async_session = async_session
        self.user_repo = user_repo
        self.user = user

    async def handle(self, query: GetUsersQuery):
        async with self.async_session.begin():
            result = await self.user_repo.find_all_users_with_filter(
                is_superadmin=self.user.checkIsSuperadmin,
                user_id=self.user.id,
                page_size=query.page_size,
                search=query.search,
                sort_by=query.sort_by,
                is_banned=query.isBanned,
                status=query.status,
                offset=calculateOffset(page=query.page, page_size=query.page_size),
                order_by=query.order_by,
            )

        setActorContext(user_id=self.user.id)

        return ApiCollectionResponse(
            status="success",
            message="Retrieved users successfully.",
            error=None,
            data=[
                UserDto(
                    id=u.id,
                    email=u.email,
                    first_name=u.first_name,
                    last_name=u.last_name,
                    asset_identifier=u.asset.file_path if u.asset is not None else None,
                    bio=u.bio,
                    code=u.code,
                    status=u.status,
                    role=RoleDto(id=u.roles[0].id, role=u.roles[0].role)
                    if len(u.roles) > 0
                    else None,
                    isBanned=u.isBanned,
                    created_at=u.created_at,
                    updated_at=u.created_at,
                    created_by=f"{u.creator.first_name} {u.creator.last_name}"
                    if u.creator is not None
                    else "System",
                )
                for u in (result["users"] or [])
            ],
            metadata=calculatePaginationParmas(
                page=query.page, page_size=query.page_size, total=result["total"]
            ),
        )
