from pathlib import Path
from uuid import uuid4

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.commands.asset.update_asset_command import UpdateAssetCommand
from src.application.handlers.asset.shared import UPLOAD_PATH, allowed_exts, allowed_max_size
from src.domain.dtos.asset.asset_dtos import AssetDto
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.entities.user_entity import UserEntity
from src.domain.utils.cache.cache_key import CacheKey
from src.domain.utils.cache.redis_helper import CacheManager
from src.infrastructure.repositories.asset.asset_repository import AssetRepositoy


class UpdateAssetHandler:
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

    async def handle(self, command: UpdateAssetCommand):
        file = command.file
        file_ext = Path(file.filename or "").suffix.lower()
        file_size = file.size

        if file_ext not in allowed_exts:
            raise HTTPException(
                status_code=status.HTTP_406_NOT_ACCEPTABLE,
                detail=f"Systerm doesn't support this extension: {file_ext}",
            )

        if file_size > allowed_max_size:
            raise HTTPException(
                status_code=status.HTTP_406_NOT_ACCEPTABLE,
                detail="Your uploaded file is too big, allowed only maximum 1 MB.",
            )

        if not self.user.hasUser:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found!",
            )

        if not self.user.hasAsset:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Profile not found!",
            )

        # @! delete old file from hard-drive
        old_file_name = self.user.profile_file_name
        file_dest_absolute_path = UPLOAD_PATH / old_file_name
        file_dest_absolute_path.unlink(missing_ok=True)

        # @! prepare file metadata for new file upload
        random_name = uuid4().hex
        file_name = f"svi_aec_{random_name}{file_ext}"
        file_dest_absolute_path = UPLOAD_PATH / file_name
        accessible_path = f"/assets/{file_name}"

        async with self.async_session.begin():
            asset_model = await self.asset_repo.find_asset_by_id(self.user.profile_id)
            if asset_model is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Profile does not exist, can not procceed to update!",
                )

            asset_model.file_name = file_name
            asset_model.file_size = file_size
            asset_model.file_type = file.content_type
            asset_model.file_extension = file_ext
            asset_model.file_path = accessible_path
            asset_model.updated_by = self.user.full_name

            await self.async_session.flush()
            await self.async_session.refresh(asset_model)

        with file_dest_absolute_path.open("wb") as upload_destination:
            while binary_chunk := await file.read(1024 * 1024):
                upload_destination.write(binary_chunk)

        cache_key = CacheKey.get_user_info_cache_key(email=self.user.email)
        await self.cache_manager.wipe_out_cache(key=cache_key)

        return ApiSingletonResponse(
            status="success",
            message="Ok",
            data=AssetDto(
                file_name=asset_model.file_name,
                file_type=asset_model.file_type,
                file_size=asset_model.file_size,
                path=asset_model.file_path,
                created_at=self.user.created_at,
                updated_at=self.user.updated_at,
            ),
        )
