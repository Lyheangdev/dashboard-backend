from dataclasses import dataclass

from fastapi import UploadFile


@dataclass(frozen=True)
class UpdateAssetCommand:
    file: UploadFile
