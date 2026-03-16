import logging
import uuid
from typing import TYPE_CHECKING, override

if TYPE_CHECKING:
    from types_aiobotocore_s3.client import S3Client

from src.application.interfaces.s3_service import S3ServiceInterface
from src.infrastructure.config.settings import settings
from src.presentation.api.schemas.files import FileDownloadUrlsSchema, FileUploadUrlSchema

logger = logging.getLogger(__name__)


class S3Service(S3ServiceInterface):
    def __init__(self, s3_client: "S3Client") -> None:
        self.s3_client = s3_client

    async def _get_presigned_url(self, operation_type: str, key: str, has_content_type: bool = False) -> str:
        params = {"Bucket": settings.MINIO_BUCKET, "Key": key}

        if has_content_type:
            params["ContentType"] = "*/*"

        url = await self.s3_client.generate_presigned_url(
            operation_type,
            Params=params,
            ExpiresIn=3600,
        )
        logger.info(
            "Generated S3 presigned URL: operation=%s bucket=%s key=%s has_content_type=%s",
            operation_type,
            settings.MINIO_BUCKET,
            key,
            has_content_type,
        )
        return url

    @override
    async def get_upload_url(self, filename: str) -> FileUploadUrlSchema:
        key = f"{uuid.uuid4()!s}_{filename}"
        url = (await self._get_presigned_url("put_object", key, True)).replace(settings.MINIO_HOST, settings.MINIO_HOST + "/media")
        logger.info("Prepared S3 upload URL: filename=%s key=%s", filename, key)
        return FileUploadUrlSchema(key=key, url=url)  # pyright: ignore[reportArgumentType]

    @override
    async def get_download_urls(self, keys: list[str]) -> FileDownloadUrlsSchema:
        data: list[FileUploadUrlSchema] = []
        logger.info("Preparing S3 download URLs: keys_count=%s", len(keys))

        for key in keys:
            url = (await self._get_presigned_url("get_object", key, False)).replace(settings.MINIO_HOST, settings.MINIO_HOST + "/media")
            data.append(FileUploadUrlSchema(key=key, url=url))  # pyright: ignore[reportArgumentType]

        logger.info("Prepared S3 download URLs: keys_count=%s", len(data))
        return FileDownloadUrlsSchema(urls=data)
