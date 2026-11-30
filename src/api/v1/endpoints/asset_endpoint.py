from fastapi import APIRouter, UploadFile

from src.api.dependencies.depatcher_deps import DispatcherDeps
from src.application.commands.asset.create_asset_command import CreateAssetCommand
from src.application.commands.asset.delete_asset_command import DeleteAssetCommand
from src.application.commands.asset.update_asset_command import UpdateAssetCommand
from src.domain.dtos.asset.asset_dtos import AssetDto
from src.domain.dtos.response_dtos import ApiSingletonResponse
from src.domain.enums.endpoint_tag_enum import EApiTag
from src.infrastructure.logging.config import get_logger

logger = get_logger("Asset Resource")
router = APIRouter(prefix="/admin/assets", tags=[EApiTag.ASSETS])


@router.post(
    "/my-profile",
    response_model=ApiSingletonResponse[AssetDto],
    name="Upload my profile",
)
async def uploadFileByte(file: UploadFile, dispatcher: DispatcherDeps):
    return await dispatcher.handle(CreateAssetCommand(file=file))


@router.put(
    "/my-profile",
    response_model=ApiSingletonResponse[AssetDto],
    name="Update my profile",
)
async def updateFileByte(file: UploadFile, dispatcher: DispatcherDeps):
    return await dispatcher.handle(UpdateAssetCommand(file=file))


@router.delete("/my-profile", response_model=ApiSingletonResponse[None], name="Delete my profile")
async def deleteFile(dispatcher: DispatcherDeps):
    return await dispatcher.handle(DeleteAssetCommand())
