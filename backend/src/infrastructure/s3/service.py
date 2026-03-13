import uuid

from aiobotocore.client import AioBaseClient

from src.application.interfaces.s3_service import S3ServiceInterface
from src.infrastructure.config.settings import settings
from src.presentation.api.schemas.files import FileDownloadUrlsSchema, FileUploadUrlSchema


class S3Service(S3ServiceInterface):
    def __init__(self, s3_client: AioBaseClient) -> None:
        self.s3_client = s3_client

    async def _get_presigned_url(self, operation_type: str, key: str) -> str:
        url = await self.s3_client.generate_presigned_url(
            operation_type,
            Params={"Bucket": settings.MINIO_BUCKET, "Key": key},
            ExpiresIn=3600,
        )

        return url.replace(settings.MINIO_HOST, settings.HOST_NAME, 1)

    async def get_upload_url(self, filename: str) -> FileUploadUrlSchema:
        key = f"{uuid.uuid4()!s}_{filename}"
        url = await self._get_presigned_url("put_object", key)
        return FileUploadUrlSchema(key=key, url=url)  # pyright: ignore[reportArgumentType]

    async def get_download_urls(self, keys: list[str]) -> FileDownloadUrlsSchema:
        data: list[FileUploadUrlSchema] = []

        for key in keys:
            url = await self._get_presigned_url("get_object", key)
            data.append(FileUploadUrlSchema(key=key, url=url))  # pyright: ignore[reportArgumentType]

        return FileDownloadUrlsSchema(urls=data)
