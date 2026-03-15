from dishka.integrations.fastapi import DishkaRoute, FromDishka
from fastapi import APIRouter, status

from src.application.commands.user.refresh_token.dto import RefreshTokenInput
from src.application.commands.user.refresh_token.handler import RefreshTokenUsecase
from src.presentation.api.schemas.user import RefreshTokenSchema, TokenReadSchema

router = APIRouter(prefix="/users/token", tags=["Пользователи"], route_class=DishkaRoute)


@router.post(
    "/refresh",
    status_code=status.HTTP_200_OK,
    summary="Обновить access токен",
    description="Принимает refresh token и возвращает новую пару токенов авторизации.",
    response_description="Новая пара access/refresh токенов.",
    responses={
        200: {"description": "Токены успешно обновлены."},
        401: {"description": "Refresh token недействителен или истёк."},
        422: {"description": "Некорректные входные данные."},
    },
)
async def refresh_token(
    body: RefreshTokenSchema,
    usecase: FromDishka[RefreshTokenUsecase],
) -> TokenReadSchema:
    result = await usecase.execute(
        RefreshTokenInput(refresh_token=body.refresh_token)
    )

    return TokenReadSchema(
        access_token=result.access_token,
        refresh_token=result.refresh_token,
    )
