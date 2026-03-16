import logging
from aiobotocore.session import AioSession, get_session
from botocore.config import Config
from typing import Any

from src.infrastructure.config.settings import settings

session: AioSession = get_session()
logger = logging.getLogger(__name__)


def _unwrap_secret(value: Any) -> str:
    if hasattr(value, "get_secret_value"):
        return value.get_secret_value()
    return str(value)


async def create_s3_client(url: str | None = None) -> Any:
    endpoint_url = url or settings.MINIO_ENDPOINT
    logger.info(
        "Creating S3 client: endpoint_url=%s bucket=%s",
        endpoint_url,
        settings.MINIO_BUCKET,
    )
    return session.create_client( # pyright: ignore[reportCallIssue]
        "s3",
        endpoint_url=endpoint_url,
        aws_secret_access_key=_unwrap_secret(settings.MINIO_ROOT_PASSWORD),
        aws_access_key_id=settings.MINIO_ROOT_USER,
        region_name="us-east-1",
        verify=False,
        config=Config(signature_version="s3v4", s3={"addressing_style": "path"}), # pyright: ignore[reportArgumentType]
    )


async def init_s3() -> None:
    async with await create_s3_client() as client:
        response = await client.list_buckets()
        bucket_names = {b["Name"] for b in response.get("Buckets", [])}
        logger.info("S3 buckets discovered: count=%s", len(bucket_names))

        if settings.MINIO_BUCKET not in bucket_names:
            logger.info("Creating S3 bucket: bucket=%s", settings.MINIO_BUCKET)
            await client.create_bucket(Bucket=settings.MINIO_BUCKET)
        else:
            logger.info("S3 bucket already exists: bucket=%s", settings.MINIO_BUCKET)
