from collections.abc import AsyncGenerator

from aiobotocore.client import AioBaseClient
from dishka import Provider, Scope, provide

from src.application.interfaces.s3_service import S3ServiceInterface
from src.infrastructure.s3.engine import create_s3_client
from src.infrastructure.s3.service import S3Service


class S3Provider(Provider):
    @provide(scope=Scope.REQUEST)
    async def get_s3_client(self) -> AsyncGenerator[AioBaseClient, None]:
        client_context = await create_s3_client()
        async with client_context as client:
            yield client

    @provide(scope=Scope.REQUEST)
    async def provide_s3_service(self) -> AsyncGenerator[S3ServiceInterface, None]:
        from src.infrastructure.config.settings import settings

        client_context = await create_s3_client(url=settings.MINIO_HOST)
        async with client_context as client:
            yield S3Service(client)
