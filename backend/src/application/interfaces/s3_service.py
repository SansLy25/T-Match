from typing import Protocol

from src.presentation.api.schemas.files import FileDownloadUrlsSchema, FileUploadUrlSchema


class S3ServiceInterface(Protocol):
    async def get_upload_url(self, filename: str) -> FileUploadUrlSchema:
        ...

    async def get_download_urls(self, keys: list[str]) -> FileDownloadUrlsSchema:
        ...
