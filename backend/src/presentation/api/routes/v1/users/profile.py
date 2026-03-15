from dishka.integrations.fastapi import DishkaRoute, FromDishka
from fastapi import APIRouter, Response, status

from src.application.commands.user.update_android_push_token.dto import UpdateAndroidPushTokenInput
from src.application.commands.user.update_android_push_token.handler import UpdateAndroidPushTokenUsecase
from src.application.commands.user.update_profile.dto import UpdateProfileInput
from src.application.commands.user.update_profile.handler import UpdateProfileUsecase
from src.application.queries.user.get_profile.dto import GetProfileInput
from src.application.queries.user.get_profile.interface import GetProfileQueryHandlerInterface
from src.presentation.api.dependencies.security import CurrentUserId
from src.presentation.api.schemas.user import AndroidPushTokenSchema, UserReadSchema, UserUpdateProfileSchema

router = APIRouter(prefix="/users/profile", tags=["Пользователи"], route_class=DishkaRoute)

@router.get("", status_code=status.HTTP_200_OK)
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
        public_key=result.public_key,
        description=result.description,
        photo_file_keys=result.photo_file_keys,
        ready_to_give=result.ready_to_give,
    )


@router.patch("", status_code=status.HTTP_200_OK)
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
        public_key=result.public_key,
        description=result.description,
        photo_file_keys=result.photo_file_keys,
        ready_to_give=result.ready_to_give,
    )


@router.patch("/android-push-token", status_code=status.HTTP_204_NO_CONTENT)
async def update_android_push_token(
    body: AndroidPushTokenSchema,
    user_id: CurrentUserId,
    usecase: FromDishka[UpdateAndroidPushTokenUsecase],
) -> Response:
    await usecase.execute(
        UpdateAndroidPushTokenInput(
            user_id=user_id.value,
            android_push_token=body.token,
        )
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)
