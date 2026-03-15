from dishka.integrations.fastapi import DishkaRoute, FromDishka
from fastapi import APIRouter, status

from src.application.commands.user.update_profile.dto import UpdateProfileInput
from src.application.commands.user.update_profile.handler import UpdateProfileUsecase
from src.application.queries.user.get_profile.dto import GetProfileInput
from src.application.queries.user.get_profile.interface import GetProfileQueryHandlerInterface
from src.presentation.api.dependencies.security import CurrentUserId
from src.presentation.api.schemas.user import UserReadSchema, UserUpdateProfileSchema

router = APIRouter(prefix="/users/profile", tags=["Пользователи"], route_class=DishkaRoute)


@router.get(
    "",
    status_code=status.HTTP_200_OK,
    summary="Получить профиль текущего пользователя",
    description=(
        "Возвращает данные авторизованного пользователя. "
        "Поле `ready_to_give` показывает, достаточно ли заполнен профиль для участия в рекомендациях."
    ),
    response_description="Текущий профиль пользователя.",
    responses={
        200: {"description": "Профиль успешно получен."},
        401: {"description": "Пользователь не авторизован."},
    },
)
async def get_profile(
    user_id: CurrentUserId,
    query_handler: FromDishka[GetProfileQueryHandlerInterface],
) -> UserReadSchema:
    result = await query_handler.execute(
        GetProfileInput(user_id=user_id)
    )

    return UserReadSchema(
        id=result.user_id,
        first_name=result.first_name,
        second_name=result.second_name,
        email=result.email,
        description=result.description,
        photo_file_keys=result.photo_file_keys,
        ready_to_give=result.ready_to_give,
    )


@router.patch(
    "",
    status_code=status.HTTP_200_OK,
    summary="Обновить профиль текущего пользователя",
    description=(
        "Частично обновляет редактируемые поля профиля. "
        "Поле `android_push_token` можно передать для установки или обновления токена, "
        "а `null` очищает сохранённый токен."
    ),
    response_description="Актуальное состояние профиля после обновления.",
    responses={
        200: {"description": "Профиль успешно обновлён."},
        401: {"description": "Пользователь не авторизован."},
        422: {"description": "Некорректные входные данные."},
    },
)
async def update_profile(
    body: UserUpdateProfileSchema,
    user_id: CurrentUserId,
    usecase: FromDishka[UpdateProfileUsecase],
    query_handler: FromDishka[GetProfileQueryHandlerInterface],
) -> UserReadSchema:
    await usecase.execute(
        UpdateProfileInput(
            user_id=user_id,
            description=body.description,
            photo_file_keys=body.photo_file_keys,
            android_push_token=body.android_push_token,
            update_android_push_token="android_push_token" in body.model_fields_set,
        )
    )
    result = await query_handler.execute(
        GetProfileInput(user_id=user_id)
    )

    return UserReadSchema(
        id=result.user_id,
        first_name=result.first_name,
        second_name=result.second_name,
        email=result.email,
        description=result.description,
        photo_file_keys=result.photo_file_keys,
        ready_to_give=result.ready_to_give,
    )
