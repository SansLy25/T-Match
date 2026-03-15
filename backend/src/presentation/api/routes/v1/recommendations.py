from dishka.integrations.fastapi import DishkaRoute, FromDishka
from fastapi import APIRouter, status

from src.application.commands.recommendation.get_feed.dto import (
    GetFeedInput,
    GetFeedOutput,
)
from src.application.commands.recommendation.get_feed.handler import GetFeedUsecase
from src.presentation.api.dependencies.security import CurrentUserId

router = APIRouter(prefix="/recommendations", tags=["Лента"], route_class=DishkaRoute)


@router.get(
    "",
    status_code=status.HTTP_200_OK,
    summary="Получить ленту рекомендаций",
    description=(
        "Возвращает кандидатов для знакомства. В выборку попадают только пользователи "
        "противоположного пола. Если ML-рекомендации недоступны, используется fallback-логика "
        "с тем же ограничением. Забаненный пользователь не может получать ленту рекомендаций."
    ),
    response_description="Список рекомендованных пользователей и признак использования ML.",
    responses={
        200: {"description": "Лента успешно сформирована."},
        401: {"description": "Пользователь не авторизован."},
        403: {"description": "Пользователь ограничен и не может взаимодействовать с лентой."},
    },
)
async def get_feed(
    user_id: CurrentUserId,
    usecase: FromDishka[GetFeedUsecase],
) -> GetFeedOutput:
    return await usecase.execute(GetFeedInput(user_id=user_id.value))
