from dishka.integrations.fastapi import DishkaRoute, FromDishka
from fastapi import APIRouter, HTTPException, status

from src.application.queries.user.get_profile.dto import GetProfileInput
from src.application.queries.user.get_profile.interface import GetProfileQueryHandlerInterface
from src.domain.user.exceptions import UserNotFoundError
from src.presentation.api.dependencies.security import CurrentUserId
from src.presentation.api.schemas.user import UserReadSchema

router = APIRouter(prefix="/users/profile", tags=["Пользователи"], route_class=DishkaRoute)

@router.get("", response_model=UserReadSchema, status_code=status.HTTP_200_OK)
async def get_profile(
    user_id: CurrentUserId,
    query_handler: FromDishka[GetProfileQueryHandlerInterface],
) -> UserReadSchema:
    try:
        result = await query_handler.execute(
            GetProfileInput(user_id=user_id)
        )
    except UserNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc

    return UserReadSchema(
        id=result.user_id,
        first_name=result.first_name,
        second_name=result.second_name,
        email=result.email,
        avatar_file_key=result.avatar_file_key,
    )
