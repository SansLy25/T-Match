from dishka.integrations.fastapi import DishkaRoute, FromDishka, inject
from fastapi import APIRouter, status

from src.application.interfaces.s3_service import S3ServiceInterface
from src.presentation.api.schemas.files import (
    FileDownloadUrlsSchema,
    FileUploadSchema,
    FileUploadUrlSchema,
    KeysSchema,
)

files_router = APIRouter(prefix="/files", tags=["Files"], route_class=DishkaRoute)


@files_router.post(
    "/presigned/upload_url",
    description="Получение URL-адреса для загрузки файла в S3-хранилище.",
    responses={
        status.HTTP_200_OK: {"description": "Успешное получение URL-адреса для загрузки файла в S3-хранилище."},
    },
)
async def get_upload_url(
    file_metadata: FileUploadSchema,
    file_service: FromDishka[S3ServiceInterface],
) -> FileUploadUrlSchema:
    return await file_service.get_upload_url(file_metadata.filename)


@files_router.post(
    "/presigned/download_urls",
    description="Получение URL-адреса/ов для скачивания файла/ов из S3-хранилища.",
    responses={
        status.HTTP_200_OK: {
            "description": "Успешное получение URL-адреса/ов для скачивания файла/ов из S3-хранилища."
        },
    },
)
async def get_download_urls(
    keys_data: KeysSchema,
    file_service: FromDishka[S3ServiceInterface],
) -> FileDownloadUrlsSchema:
    return await file_service.get_download_urls(keys_data.keys)
