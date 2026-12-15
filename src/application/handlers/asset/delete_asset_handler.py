from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.asset.delete_asset_command import DeleteAssetCommand
from src.application.handlers.asset.shared import UPLOAD_PATH
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.entities.user_entity import UserEntity
from src.domain.utils.cache.cache_key import CacheKey
from src.domain.utils.cache.redis_helper import CacheManager
from src.infrastructure.repositories.asset.asset_repository import AssetRepositoy


class DeleteAssetHandler:
    def __init__(
        self,
        async_session: AsyncSession,
        user: UserEntity,
        asset_repo: AssetRepositoy,
        cache_manager: CacheManager,
    ):
        self.async_session = async_session
        self.user = user
        self.asset_repo = asset_repo
        self.cache_manager = cache_manager

    async def handle(self, __: DeleteAssetCommand):
        if not self.user.hasUser:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found!",
            )

        if not self.user.hasAsset:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="This not found, can not procceed to delete!",
            )

        # @! Create asset object
        async with self.async_session.begin():
            await self.asset_repo.delete_asset_by_id(asset_id=self.user.profile_id)

        # @! Delete file from disk first
        file_name = self.user.profile_file_name
        file_dest_absolute_path = UPLOAD_PATH / file_name
        file_dest_absolute_path.unlink(missing_ok=True)

        cache_key = CacheKey.get_user_info_cache_key(code=self.user.code)
        await self.cache_manager.wipe_out_cache(key=cache_key)

        return ApiSingletonResponse(
            status="success", message="Delete asset successfully.", data=None
        )
